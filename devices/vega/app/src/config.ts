// Vega apps have no environment variables at runtime, so the API URL lives here.
// `make vega-config` writes it from your deployed stack (HACKKIT_API_URL). You can also edit it by hand.
// This URL is not a secret (the API is public), but keep it off slides anyway.
export const HACKKIT_API_URL = 'https://REPLACE-ME.execute-api.us-east-1.amazonaws.com';
export const DEVICE_ID = 'firetv-1';
export const POLL_MS = 1000;
