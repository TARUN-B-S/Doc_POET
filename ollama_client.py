import re 
import requests

OLLAM_URL="http://localhost:11434/api/generate"
MODEL="gemma4:e2b"

PAGE_SUMMARIZER_PROMPT="""You are Document summarizer, a document summarizer.

Previous context: {context}

Summarize the following page clearly and concisely. Cover all key points.
Provide the summary in this format

SUMMARY:
<Header>: <content, no bullet points, no asterisks, plain sentences>

PAGE TEXT:
{page_text}"""

FINAL_PASS_PROMPT="""You are document reviewer, a document intelligence assistant.

Given the following page summaries of a document, return a structured response in this EXACT format and nothing else:

TITLE: <a simple, specific, unique one-line title for this document>

TAG: <pick exactly one from: college-DataBase | college-DataCommunicationNetworks | college-WebProgramming | trading | tech-articles | unknown>

SUMMARY:
<Header>: <content>
<Header>: <content>
... (as many as needed, suitable for revision)

QUIZ:
Q1: <interesting question>
Q2: <interesting question>
... (at least 5 questions, be enthusiastic! Questions only, no answers)

---
PAGE SUMMARIES:
{summaries}"""

'Split the document into chunks'
def chunk_pages(text:str)->list:
    pages=re.split(r'\[Page \d+\]',text)
    return [p.strip() for p in pages if p.strip()]

'Ollama API caller'
def call_ollama(prompt:str,timeout:int =300)->str:
    payload={"model":MODEL,"prompt":prompt,"stream":False}
    try:
        response=requests.post(OLLAM_URL,json=payload)
        response.raise_for_status()
        return response.json()["response"].strip()
    except requests.exceptions.Timeout:
        print("Time out")

'summarize a single page with rolling context'
def summarize_page(page_text:str,context:str ="None so far") -> str:
    prompt=PAGE_SUMMARIZER_PROMPT.format(context=context,page_text=page_text)
    return call_ollama(prompt)

'generate title,tags,summary,quiz from the returned summary'
def final_pass(summaries:list) -> str:
    merged = "\n\n".join(summaries)
    prompt=FINAL_PASS_PROMPT.format(summaries=merged)
    return call_ollama(prompt,timeout=240)

'Pipeline control and API'
def query_ollama(text:str)->str:
    pages=chunk_pages(text)
    summaries=[]
    context="None so far"
    for i,page in enumerate(pages):
        summary=summarize_page(page,context)
        summaries.append(summary)
        context=" ".join(summary.split(".")[:3])+"."
    print("on final pass")
    return final_pass(summaries)

if(__name__=='__main__'):
    import sys 
    from pathlib import Path
    from extractor import extract_text

    text=extract_text(Path(sys.argv[1]))
    result=query_ollama(text)
    print(result)
