from pdf2image import convert_from_path
from PIL import Image 
import pytesseract
from pathlib import Path 
from concurrent.futures import ThreadPoolExecutor,as_completed


'Convert PDF pages to PIL images'
def pdf_to_images(pdf_path:Path,dpi:int =300) -> list:
    return convert_from_path(str(pdf_path),dpi=dpi)

'OCR a single image to return (page_num,text).'
def ocr_image(args:tuple)->tuple:
    page_num,image=args
    text=pytesseract.image_to_string(image)
    return (page_num,text)

'To process Multiple images in parallel to return list of texts.'
def ocr_image_parallel(images:list,max_workers:int =4)->list:
    results={}
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures={executor.submit(ocr_image,(i,img)): i for i,img in enumerate(images)}
        for future in as_completed(futures):
            page_num,text=future.result()
            results[page_num]=text
    return [results[i] for i in sorted(results)]

'Function to control full pipeline and to act as a API'
def extract_text(pdf_path: Path,dpi:int =300,max_workers:int =4)->str:
    images=pdf_to_images(pdf_path,dpi=dpi)
    text=ocr_image_parallel(images,max_workers=max_workers)
    pages=[]
    for i,text in enumerate(text,start=1):
        pages.append(f"[Page {i}]\n {text.strip("\n")}")
    return "\r\n".join(pages)

if __name__=="__main__":
    import sys 
    if(len(sys.argv))<2:
        print("Usage: extractor.py <path_to_pdf> ")
        sys.exit(1)
    result=extract_text(Path(sys.argv[1]))
    print("Preview:\n\n",result[:1000])
