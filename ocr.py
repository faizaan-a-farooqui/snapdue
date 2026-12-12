from rapidocr_onnxruntime import RapidOCR

_engine = RapidOCR()  # load models once

def extract_text(image_path: str) -> str:
    result, _ = _engine(image_path)
    if not result:
        return ""
    return "\n".join(line[1] for line in result)

if __name__ == "__main__":
    import sys
    print(extract_text(sys.argv[1]))