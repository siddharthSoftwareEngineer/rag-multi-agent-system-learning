import requests
import os

def download_range():
    base = "https://arxiv.org/pdf/2104."
    download_dir = "pdfs"

    # Create folder if not exists
    os.makedirs(download_dir, exist_ok=True)

    for i in range(5300, 5350):
        paper_id = str(i).zfill(5)
        url = base + paper_id + ".pdf"

        try:
            res = requests.get(
                url,
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=30
            )

            if res.status_code == 200:
                file_path = os.path.join(download_dir, f"page_{paper_id}.pdf")

                with open(file_path, "wb") as f:
                    f.write(res.content)

                print("Downloaded:", file_path)
            else:
                print("Not found:", paper_id)

        except Exception as e:
            print("Error:", e)

download_range()