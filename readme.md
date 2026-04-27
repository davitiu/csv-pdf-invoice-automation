
# CSV / PDF Invoice Automation Tool


An automation system, built on python that processes CSV and PDF files, generates a summary, and automatically sends output with an attachment via email.


This project demonstrates real-world python automation skills including PDF and CSV files processing, creation, and email automation.

 ## Features

 Automatic file detection system method (CSV/PDF)

 Automated processing or manual PDF/CSV file generation (totals, counts, previews)

 PDF text extraction (first-page summarization)
 
 Data cleaning (missing values, whitespace handling)

Automated email sending with attachments

Robust error handling (empty folder, multiple files, invalid formats)

Fallback system for messy or unstructured data

## How It Works

### 1. File Detection
The program first checks the data_files/ directory:

If empty → user is prompted to create invoice manually or exit

If 1 file exists → processing continues

If multiple files exist → error is raised

### 2. File Type Handling

CSV Processing

#### If the file is CSV:

Data is loaded into a pandas DataFrame

Cleaning is applied:

Remove missing values

Strip whitespace from column names

Summary is generated:

Preview using .head()

The original file is sent via email attachment.


### PDF Processing

#### If the file is PDF:

Text is extracted from the first page only

Line breaks are cleaned

If no readable text is found → fallback message is used

The original file is sent via email attachment.


### 3. Manual Entry Mode
#### If no file is found:

User enters invoice data manually or exit the program

System converts input into structured CSV or PDF format

File is saved and processed normally

### 4. Email Automation
After processing:

Summary is inserted into email body

Original file is attached

Email is sent via SMTP using secure authentication (TLS)

## 📂 Project Structure

```
project_invoice/
│
├── main.py                 # Entry point (orchestration)
├── utils.py               # All core methods
├── requirements.txt       # Dependencies
│
├── data_files/            # Input folder (CSV/PDF files)
├── sample_files/          # Example test files
└── README.md`
```
## 🧪 Sample Files (Testing Guide)
This project includes sample files to test all edge cases safely.

## 📊 CSV Samples

### File                Purpose
```
invoice.csv Normal  invoice (CSV) test
invoice.pdf Normal  invoice (PDF) test
csv_messy.csv   Extra spaces + inconsistent formatting
csv_with_nan.csv    CSV file with NAN values
csv_with_spaces.csv CSV file with extra spaces
empty.pdf   Empty PDF file
empty_headers.csv   CSV file with only headers

large.csv   Large CSV file
multiple.pdf    PDF file with multiple pages
normal.csv  CSV file with normal lowercase format
uppercase.CSV   CSV file with uppercase format
wrong_format.txt    Wrong format for this program
```

## 🧪 How to Test
Place one file at a time into data_files/

### Run the program:

python main.py
Observe in case one CSV/PDF file is presented in data_files folder:

Email sent

Summary generated

Attachments included

## 📦 Installation
1. Clone repository
git clone https://github.com/your-username/invoice-automation.git
cd invoice-automation
2. Install dependencies
Create requirements.txt:

pandas
reportlab
pypdf

Install:

pip install -r requirements.txt
## 📧 Email Setup
This project uses SMTP for sending emails.

Use Gmail app password (recommended)

Enable 2-factor authentication

## ⚠️ Important Notes
Only one file allowed per run

Supported formats: .csv, .pdf

Large CSV files are previewed onto body using .head()

PDF extraction is limited to first-page text

## 🧠 Design Philosophy
This system is built with:

Simplicity over complexity

Fail-safe behavior over strict validation

Automation over manual processing

Practical edge-case handling

🛠 Technologies Used
Python

pandas

SMTP (email automation)

PDF parsing library

OS file handling

## 📌 Example Output
CSV Case
Total orders: 5
Total price: 250

Preview:
name   price
A      50
B      40

## PDF Case
### Extracted Summary:
This is page 1 content...
🚀 Future Improvements
Better PDF table extraction

GUI interface

Cloud storage integration

Multi-file batch processing

