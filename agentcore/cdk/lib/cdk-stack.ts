import { AgentCoreApplication, type AgentCoreApplicationProps } from '@aws/agentcore-cdk';
import {
  CfnOutput,
  Duration,
  RemovalPolicy,
  Stack,
  type StackProps,
  aws_apigatewayv2 as apigw,
  aws_apigatewayv2_integrations as integrations,
  aws_certificatemanager as acm,
  aws_cloudfront as cloudfront,
  aws_cloudfront_origins as origins,
  aws_dynamodb as dynamodb,
  aws_events as events,
  aws_iam as iam,
  aws_iot as iot,
  aws_lambda as lambda,
  aws_logs as logs,
  aws_route53 as route53,
  aws_route53_targets as route53Targets,
  aws_s3 as s3,
  aws_s3_deployment as s3deploy,
} from 'aws-cdk-lib';
import { Construct } from 'constructs';
import * as fs from 'fs';
import * as path from 'path';

/** Repo root, found by walking up to AGENTS.md (works from lib/ and from compiled dist/lib/). */
function repoRoot(start = __dirname): string {
  let dir = start;
  while (!fs.existsSync(path.join(dir, 'AGENTS.md'))) {
    const parent = path.dirname(dir);
    if (parent === dir) throw new Error('AGENTS.md not found above ' + start);
    dir = parent;
  }
  return dir;
}

export interface AgentCoreStackProps extends StackProps {
  /** Props for the AgentCore application, produced by transformAgentCoreJson from agentcore/agentcore.json. */
  application: AgentCoreApplicationProps;
}

/** Topic layout shared by the agent, the device API and MQTT devices. Keep in sync with devices/adapters/base.py. */
const TOPIC_PREFIX = 'hackkit';

/**
 * A short, typeable name for the device API: https://r2r.avinashdalvi.com/events instead of the
 * execute-api URL (which keeps working). The avinashdalvi.com zone is hosted in Route 53 in the team account.
 * Set `zoneId` to '' to turn it off.
 */
const API_CUSTOM_DOMAIN = { domainName: 'r2r.avinashdalvi.com', zoneName: 'avinashdalvi.com', zoneId: 'ZR6Z046YX97UO' };

/** A short name for the dashboard (CloudFront), in the same zone: https://ghosts.avinashdalvi.com. '' turns it off. */
const UI_DOMAIN = 'ghosts.avinashdalvi.com';

/**
 * One stack for the whole kit:
 *   - AgentCore application (runtime + memory) declared in agentcore/agentcore.json
 *   - Device plane: events table, EventBridge bus, HTTP API, IoT Core rule
 *   - Live dashboard: S3 + CloudFront
 *
 * Devices talk to the HTTP API (or MQTT). The API stores the event, publishes it on the bus and,
 * when asked, invokes the agent. The agent acts on devices through the `device_send` tool, which
 * writes a command that devices pick up over MQTT or by polling the API.
 */
export class AgentCoreStack extends Stack {
  public readonly application: AgentCoreApplication;

  constructor(scope: Construct, id: string, props: AgentCoreStackProps) {
    super(scope, id, props);
    this.application = new AgentCoreApplication(this, 'Application', props.application);
    const agent = this.application.runtime('agent');

    // ---- Device plane -------------------------------------------------------------------------
    const table = new dynamodb.Table(this, 'Events', {
      partitionKey: { name: 'pk', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'sk', type: dynamodb.AttributeType.STRING },
      billingMode: dynamodb.BillingMode.PAY_PER_REQUEST,
      timeToLiveAttribute: 'ttl',
      removalPolicy: RemovalPolicy.DESTROY, // hackathon stack: tear down cleanly
    });

    const bus = new events.EventBus(this, 'Bus', { eventBusName: `${TOPIC_PREFIX}-${this.stackName}` });

    const deviceApi = new lambda.Function(this, 'DeviceApi', {
      runtime: lambda.Runtime.PYTHON_3_13,
      handler: 'handler.handler',
      code: lambda.Code.fromAsset(path.join(repoRoot(), 'services', 'device_api')),
      // API Gateway still cuts HTTP requests at 30 s. The longer timeout is for the async agent copy that POST /events
      // starts (handler.post_event), which may run a waiting line right after its own turn (handler.run_turns).
      timeout: Duration.seconds(300),
      retryAttempts: 0, // a retried async agent call would make a ghost say its line twice
      memorySize: 512,
      logGroup: new logs.LogGroup(this, 'DeviceApiLogs', {
        retention: logs.RetentionDays.ONE_WEEK,
        removalPolicy: RemovalPolicy.DESTROY,
      }),
      environment: {
        TABLE_NAME: table.tableName,
        BUS_NAME: bus.eventBusName,
        AGENT_RUNTIME_ARN: agent.runtimeArn,
        TOPIC_PREFIX,
        // Ghost Channels (docs/demo-scenes.md): wake words, the reply window after a ghost asks, one demo session.
        WAKE_PHRASE: 'ghost,spirits',
        REPLY_WINDOW_SECONDS: '45',
        DEMO_SESSION_ID: 'ghost-channels-demo-session-0000000001',
      },
    });
    table.grantReadWriteData(deviceApi);
    bus.grantPutEventsTo(deviceApi);
    agent.grantInvoke(deviceApi);
    // POST /events invokes this same function asynchronously to run the agent. A separate policy (not the
    // role's default policy) avoids a circular dependency between the function and its own ARN.
    new iam.Policy(this, 'DeviceApiSelfInvoke', {
      statements: [new iam.PolicyStatement({ actions: ['lambda:InvokeFunction'], resources: [deviceApi.functionArn] })],
    }).attachToRole(deviceApi.role!);

    const httpApi = new apigw.HttpApi(this, 'HttpApi', {
      corsPreflight: {
        allowOrigins: ['*'],
        allowMethods: [apigw.CorsHttpMethod.GET, apigw.CorsHttpMethod.POST],
        allowHeaders: ['content-type'],
      },
    });
    const integration = new integrations.HttpLambdaIntegration('DeviceApiIntegration', deviceApi);
    for (const [route, method] of [
      ['/events', apigw.HttpMethod.POST],
      ['/events', apigw.HttpMethod.GET],
      ['/commands', apigw.HttpMethod.GET],
      ['/ask', apigw.HttpMethod.POST],
    ] as const) {
      httpApi.addRoutes({ path: route, methods: [method], integration });
    }

    // Custom domain for the API: a DNS-validated certificate, an API Gateway domain mapped to the default stage,
    // and an alias record. All new resources: the execute-api URL is unchanged.
    let apiCustomUrl: string | undefined;
    if (API_CUSTOM_DOMAIN.zoneId) {
      const zone = route53.HostedZone.fromHostedZoneAttributes(this, 'ApiZone', {
        hostedZoneId: API_CUSTOM_DOMAIN.zoneId,
        zoneName: API_CUSTOM_DOMAIN.zoneName,
      });
      const certificate = new acm.Certificate(this, 'ApiCertificate', {
        domainName: API_CUSTOM_DOMAIN.domainName,
        validation: acm.CertificateValidation.fromDns(zone),
      });
      const domain = new apigw.DomainName(this, 'ApiDomain', { domainName: API_CUSTOM_DOMAIN.domainName, certificate });
      new apigw.ApiMapping(this, 'ApiDomainMapping', { api: httpApi, domainName: domain, stage: httpApi.defaultStage });
      new route53.ARecord(this, 'ApiDomainRecord', {
        zone,
        recordName: API_CUSTOM_DOMAIN.domainName,
        target: route53.RecordTarget.fromAlias(
          new route53Targets.ApiGatewayv2DomainProperties(domain.regionalDomainName, domain.regionalHostedZoneId),
        ),
      });
      apiCustomUrl = `https://${API_CUSTOM_DOMAIN.domainName}`;
    }

    // MQTT devices publish to hackkit/events/<deviceId>; the same Lambda ingests them.
    const ruleRole = new iam.Role(this, 'IotRuleRole', { assumedBy: new iam.ServicePrincipal('iot.amazonaws.com') });
    deviceApi.grantInvoke(ruleRole);
    const rule = new iot.CfnTopicRule(this, 'DeviceEventsRule', {
      topicRulePayload: {
        sql: `SELECT *, topic(3) AS deviceId FROM '${TOPIC_PREFIX}/events/+'`,
        awsIotSqlVersion: '2016-03-23',
        actions: [{ lambda: { functionArn: deviceApi.functionArn } }],
      },
    });
    deviceApi.addPermission('AllowIotRule', {
      principal: new iam.ServicePrincipal('iot.amazonaws.com'),
      sourceArn: rule.attrArn,
    });

    // ---- Agent permissions: read/write events, publish to the bus and to device command topics --
    agent.grantReadWrite(table);
    bus.grantPutEventsTo(agent);
    agent.grant(['iot:Publish'], [`arn:${this.partition}:iot:${this.region}:${this.account}:topic/${TOPIC_PREFIX}/commands/*`]);
    agent.grant(['iot:DescribeEndpoint'], ['*']);
    agent.addEnvironmentVariable('TABLE_NAME', table.tableName);
    agent.addEnvironmentVariable('BUS_NAME', bus.eventBusName);
    agent.addEnvironmentVariable('TOPIC_PREFIX', TOPIC_PREFIX);
    // Pinned here because the runtime never sees .env.local. Matches DEFAULT_MODEL_ID in app/agent/model/load.py.
    agent.addEnvironmentVariable('MODEL_ID', 'us.amazon.nova-2-lite-v1:0');

    // ---- Ghost voices: the agent synthesizes with Polly, saves the MP3 under audio/, and sends the TV a
    // presigned URL in a `speak` command. Clips only matter for the demo, so they expire after a day.
    const audioBucket = new s3.Bucket(this, 'AudioBucket', {
      blockPublicAccess: s3.BlockPublicAccess.BLOCK_ALL,
      enforceSSL: true,
      removalPolicy: RemovalPolicy.DESTROY,
      autoDeleteObjects: true,
      lifecycleRules: [{ expiration: Duration.days(1) }],
    });
    agent.grant(['s3:PutObject', 's3:GetObject'], [audioBucket.arnForObjects('audio/*')]);
    agent.grant(['polly:SynthesizeSpeech'], ['*']); // Polly has no resource-level scoping for plain synthesis
    agent.addEnvironmentVariable('AUDIO_BUCKET', audioBucket.bucketName);

    // ---- Live dashboard ---------------------------------------------------------------------------
    const siteBucket = new s3.Bucket(this, 'DashboardBucket', {
      blockPublicAccess: s3.BlockPublicAccess.BLOCK_ALL,
      enforceSSL: true,
      removalPolicy: RemovalPolicy.DESTROY,
      autoDeleteObjects: true,
    });
    // Named explicitly: the auto-generated name collides with an access control left behind by a
    // failed first deploy, and CloudFront names are unique per account.
    const oac = new cloudfront.S3OriginAccessControl(this, 'DashboardOac', {
      originAccessControlName: `${this.stackName}-${this.region}-dashboard`,
    });
    // The dashboard's custom domain needs its certificate in us-east-1, which is where this stack is.
    const uiZone =
      UI_DOMAIN && API_CUSTOM_DOMAIN.zoneId
        ? route53.HostedZone.fromHostedZoneAttributes(this, 'UiZone', {
            hostedZoneId: API_CUSTOM_DOMAIN.zoneId,
            zoneName: API_CUSTOM_DOMAIN.zoneName,
          })
        : undefined;
    const uiCertificate = uiZone
      ? new acm.Certificate(this, 'UiCertificate', {
          domainName: UI_DOMAIN,
          validation: acm.CertificateValidation.fromDns(uiZone),
        })
      : undefined;
    const distribution = new cloudfront.Distribution(this, 'Dashboard', {
      defaultRootObject: 'index.html',
      ...(uiCertificate ? { domainNames: [UI_DOMAIN], certificate: uiCertificate } : {}),
      defaultBehavior: {
        origin: origins.S3BucketOrigin.withOriginAccessControl(siteBucket, { originAccessControl: oac }),
        viewerProtocolPolicy: cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
      },
    });
    new s3deploy.BucketDeployment(this, 'DashboardDeploy', {
      destinationBucket: siteBucket,
      distribution,
      sources: [
        s3deploy.Source.asset(path.join(repoRoot(), 'web', 'dashboard')),
        // The dashboard reads the API URL from config.json, so no URL is baked into the HTML.
        s3deploy.Source.jsonData('config.json', { apiUrl: httpApi.apiEndpoint }),
      ],
    });

    new CfnOutput(this, 'ApiUrl', { value: httpApi.apiEndpoint });
    if (apiCustomUrl) new CfnOutput(this, 'ApiCustomUrl', { value: apiCustomUrl });
    new CfnOutput(this, 'DashboardUrl', { value: `https://${distribution.distributionDomainName}` });
    if (uiZone) {
      new route53.ARecord(this, 'UiDomainRecord', {
        zone: uiZone,
        recordName: UI_DOMAIN,
        target: route53.RecordTarget.fromAlias(new route53Targets.CloudFrontTarget(distribution)),
      });
      new CfnOutput(this, 'UiUrl', { value: `https://${UI_DOMAIN}` });
    }
    new CfnOutput(this, 'AgentRuntimeArn', { value: agent.runtimeArn });
    new CfnOutput(this, 'EventBusName', { value: bus.eventBusName });
    new CfnOutput(this, 'AudioBucketName', { value: audioBucket.bucketName });
  }
}
