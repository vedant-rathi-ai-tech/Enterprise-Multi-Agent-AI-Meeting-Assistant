import ssl
import urllib.error
import urllib.request
import whisper

_model = None

def get_model():
    global _model
    if _model is None:
        try:
            _model = whisper.load_model("base")
        except urllib.error.URLError as err:
            reason = err.reason
            reason_text = str(reason)
            if isinstance(reason, ssl.SSLError) or "CERTIFICATE_VERIFY_FAILED" in reason_text:
                original_urlopen = urllib.request.urlopen

                def urlopen_unverified(*args, **kwargs):
                    if "context" not in kwargs:
                        kwargs["context"] = ssl._create_unverified_context()
                    return original_urlopen(*args, **kwargs)

                urllib.request.urlopen = urlopen_unverified
                try:
                    _model = whisper.load_model("base")
                finally:
                    urllib.request.urlopen = original_urlopen
            else:
                raise
    return _model

def transcribe_audio(
    audio_path: str
):
    model = get_model()
    result = model.transcribe(
        audio_path
    )

    return result["text"]