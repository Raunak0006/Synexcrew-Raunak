from googletrans import Translator

class TranslationService:
    def __init__(self):
        self.translator = Translator()
        self.supported_languages = {
            'en': 'English',
            'hi': 'Hindi',
            'ta': 'Tamil',
            'te': 'Telugu'
        }

    def translate(self, text: str, target_lang: str = 'en') -> str:
        try:
            if target_lang not in self.supported_languages:
                raise ValueError(f"Unsupported language: {target_lang}")
            
            if target_lang == 'en':
                return text
            
            translation = self.translator.translate(text, dest=target_lang)
            return translation.text
            
        except Exception as e:
            print(f"Translation error: {str(e)}")
            return text

    def get_supported_languages(self) -> dict:
        return self.supported_languages