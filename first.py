import re
text="hello_world, too_far"
print(re.findall(r"\b[a-z]+_?:_[a-z]+)+\b",text))