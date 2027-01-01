"""tr.py KEY: the address that translates a caption back into English"""
import urllib.parse,json,sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"
print("https://translate.google.com/?sl=lv&tl=en&op=translate&text="+urllib.parse.quote(json.load(open(R+"captions.json"))[sys.argv[1]].split(" #")[0]))
