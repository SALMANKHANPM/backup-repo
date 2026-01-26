import gcld3
print(dir(gcld3))

from gcld3 import NNetLanguageIdentifier

detector = NNetLanguageIdentifier(min_num_bytes=5, max_num_bytes=1000)

result = detector.FindLanguage("Hello")

print(result.language)
print(result.probability)
print(result.is_reliable)
print(result.proportion)