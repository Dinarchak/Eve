from eve.domain.ports import SpeechRecogniser, RecognitionUpdate
from vosk import Model, KaldiRecognizer
import json

class VoskSpeechRec(SpeechRecogniser):
    def __init__(self, model_path_: str, sample_rate: int):
        self.model = Model(model_path_)
        self.rec = KaldiRecognizer(self.model, sample_rate)
        self.last_partial = ''
        

    def feed(self, chunk: bytes) -> None | RecognitionUpdate:
        if self.rec.AcceptWaveform(chunk):
            text = json.loads(self.rec.Results()).get('text', '').strip()
            return RecognitionUpdate(text, True)
        partial = json.loads(self.rec.PartialResult()).get('text', '').strip()
        if partial == self.last_partial:
            return None
        self.last_partial = partial
        return RecognitionUpdate(partial, False)
    
    def finalize(self) -> str:
        text = json.loads(self._rec.FinalResult()).get("text", "").strip()
        self.reset()
        return text

    def reset(self) -> None:
        self._rec.Reset()
        self._last_partial = ""