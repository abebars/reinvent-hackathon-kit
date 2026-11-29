import state
from cast import placeholder_cast
from speaker import NullSpeaker, PollySpeaker, default_speaker
from state import DynamoStateStore, MemoryStateStore
from tools import device


def test_a_reply_window_opens_expires_and_closes(monkeypatch):
    store = MemoryStateStore()
    store.open_reply_window("bee-1", "ghost-a", seconds=45)
    assert store.reply_window("bee-1")["ghostId"] == "ghost-a"
    later = state.now_ms() + 46_000
    monkeypatch.setattr(state, "now_ms", lambda: later)
    assert store.reply_window("bee-1") is None
    store.open_reply_window("bee-1", "ghost-b")
    store.close_reply_window("bee-1")
    assert store.reply_window("bee-1") is None


class FakeStateTable:
    def __init__(self):
        self.item = None

    def put_item(self, Item):  # noqa: N803
        self.item = Item

    def get_item(self, Key):  # noqa: N803
        return {"Item": self.item} if self.item and self.item["pk"] == Key["pk"] else {}

    def delete_item(self, Key):  # noqa: N803
        self.item = None


def test_the_shared_table_holds_the_window_the_handler_can_read(monkeypatch):
    table = FakeStateTable()
    monkeypatch.setattr(device, "_clients", {"table": table})
    store = DynamoStateStore()
    store.open_reply_window("bee-1", "ghost-a")
    assert (table.item["pk"], table.item["sk"], table.item["ghostId"]) == ("state#bee-1", "reply-window", "ghost-a")
    assert store.reply_window("bee-1")["ghostId"] == "ghost-a"
    store.close_reply_window("bee-1")
    assert store.reply_window("bee-1") is None


class FakePolly:
    def __init__(self):
        self.calls = []

    def synthesize_speech(self, **kwargs):
        self.calls.append(kwargs)

        class Body:
            @staticmethod
            def read():
                return b"mp3-bytes"

        return {"AudioStream": Body()}


class FakeS3:
    def __init__(self):
        self.puts = []

    def put_object(self, **kwargs):
        self.puts.append(kwargs)

    def generate_presigned_url(self, op, Params, ExpiresIn):  # noqa: N803
        return f"https://s3.example.invalid/{Params['Key']}?expires={ExpiresIn}"


def test_polly_makes_an_mp3_in_the_ghosts_voice_and_returns_a_url():
    polly, s3 = FakePolly(), FakeS3()
    ghost = placeholder_cast()[1]  # Matthew
    url = PollySpeaker("audio-bucket", polly=polly, s3=s3).speak(ghost, "Per my last haunting.")
    assert polly.calls[0]["VoiceId"] == "Matthew"
    assert polly.calls[0]["Engine"] == "neural"
    assert polly.calls[0]["OutputFormat"] == "mp3"
    assert s3.puts[0]["Bucket"] == "audio-bucket"
    assert s3.puts[0]["Key"].startswith("audio/")
    assert s3.puts[0]["Body"] == b"mp3-bytes"
    assert url.startswith("https://s3.example.invalid/audio/")


def test_the_speaker_is_off_without_a_bucket(monkeypatch):
    monkeypatch.delenv("AUDIO_BUCKET", raising=False)
    assert isinstance(default_speaker(), NullSpeaker)
    monkeypatch.setenv("AUDIO_BUCKET", "audio-bucket")
    assert isinstance(default_speaker(), PollySpeaker)
