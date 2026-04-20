import sys 
from pathlib import Path 
from extractor import extract_text
from ollama_client import query_ollama
from organiser import organise 

def main(pdf_path:str):
    path=Path(pdf_path)
    print(f"Workflow started for {path.name}")
    
    text=extract_text(path)
    print("Extraction done")
    
    response=query_ollama(text)
    print("ollama done")

    organise(path,response)
    print("Saved")

if __name__=="__main__":
    if(len(sys.argv))<2:
        print("Usage: doc_poet.py <path_to_pdf>")
        sys.exit(1)
    main(sys.argv[1])
    
