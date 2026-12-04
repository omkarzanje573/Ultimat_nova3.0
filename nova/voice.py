import threading


def transcribe_audio(file_path: str, model_name: str = "small") -> dict:
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError("Install faster-whisper to enable local transcription") from exc
    model = WhisperModel(model_name, device="cuda", compute_type="int8")
    segments, info = model.transcribe(file_path, beam_size=5)
    text = "".join(segment.text for segment in segments).strip()
    return {"text": text, "language": info.language}


class VoiceManager:
    def __init__(self) -> None:
        self.listening = False
        self.lock = threading.Lock()

    def start(self) -> dict:
        with self.lock:
            self.listening = True
        return {"ok": True, "status": "listening"}

    def stop(self) -> dict:
        with self.lock:
            self.listening = False
        return {"ok": True, "status": "idle"}

    def status(self) -> dict:
        with self.lock:
            return {"listening": self.listening}


voice_manager = VoiceManager()
