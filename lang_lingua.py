# from lingua import Language, LanguageDetectorBuilder

# languages = [Language.ENGLISH, Language.FRENCH, Language.GERMAN, Language.SPANISH]
# detector = LanguageDetectorBuilder.from_all_languages().build()
# language = detector.detect_language_of("hello")

# print(language)

# from sarvamai import SarvamAI

# client = SarvamAI(
#     api_subscription_key="sk_v6l3jrtx_LAYcYX1G0CDE52zuYsNPjFZy",
# )


# response = client.text.identify_language(
#     input="హలోhello",
# )


# print(response)

from deep_translator import single_detection,batch_detection

print(batch_detection(["హలో" ,"hello"], api_key="ce1cc50ed165676f30881ab608cb1d22"))