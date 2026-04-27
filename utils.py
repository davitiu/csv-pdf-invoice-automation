from pypdf import PdfReader
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
import os
import pandas as pd
import smtplib

def csv_to_pdf(df, file_path, file_name):
    """
     Converts a pandas DataFrame into a formatted PDF file.

     This function takes structured tabular data (DataFrame),
     formats it into a table layout, and exports it as a PDF document.

     Note:
         This function uses a PDF generation library (e.g. ReportLab)
         and is responsible only for formatting and exporting.

     Args:
         df (pandas.DataFrame): Input tabular data.
         file_path (str): Destination path for generated PDF file.
         file_name (str): Destination filename for generated PDF file.

     Returns:
         None
     """
    file_path = file_path + "/" + file_name
    table_data = [df.columns.tolist()] + df.values.tolist()
    doc = SimpleDocTemplate(file_path, pagesize=letter)
    table = Table(table_data)
    style = TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
        ("BACKGROUND", (0, 1), (-1, -1), colors.beige),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
    ])
    table.setStyle(style)

    # Build PDF
    doc.build([table])
    print(f"PDF saved as {file_name}")
    try:
        reader = PdfReader(file_path)
        print(f"PDF has {len(reader.pages)} page(s).")
    except Exception as e:
        print(f"Error reading PDF: {e}")

def manual_entry():
    """
      Handles manual invoice creation when no file is present in the directory.

      This function prompts the user to input invoice data manually,
      then structures it into a DataFrame and optionally saves it
      as a CSV or PDF file for further processing.

      Workflow:
          - Collect user input
          - Validate basic fields
          - Convert input into structured DataFrame
          - Save file to working directory (CSV/PDF format)

      Returns:
          pandas.DataFrame: Created invoice data
      """


    order_id_list = []
    product_list = []
    quantity_list = []
    price_list = []
    while True:
        order_id = input("Enter order id: ")
        product = input("Enter product name: ")
        quantity = input("Enter quantity: ")
        price = input("Enter price: ")
        quit_prompt = input("Are you sure you want to quit? y/n: \n").lower()
        order_id_list.append(order_id)
        product_list.append(product)
        quantity_list.append(quantity)
        price_list.append(price)
        if quit_prompt == "n":
            continue
        elif quit_prompt == "y":
            break
    data = {"order_id": order_id_list,
        "product": product_list,
        "quantity": quantity_list,
        "price": price_list}
    df = pd.DataFrame(data)


    prompt = input("Do you want to save as pdf or csv?").lower()
    if prompt == "csv":
        df.to_csv('data_files/invoice.csv', index=False)
    elif prompt == "pdf":
        csv_to_pdf(df=df, file_path="data_files", file_name="invoice.pdf")
    else:
        raise ValueError("Please enter either 'csv' or 'pdf'")



def create_summary(obj):
    """
     Generates a text summary from either CSV or PDF data.

     This function detects the file type (CSV or PDF content)
     and generates a structured summary for email reporting.

     Behavior:
         - CSV: calculates totals and provides preview (.head())
         - PDF: extracts text from first page only
         - Returns formatted string for email body

     Args:
         obj (dict or DataFrame or list):
             Input data extracted from CSV or PDF processing.

     Returns:
         str: Human-readable summary for email body.
     """
    if isinstance(obj, pd.DataFrame):
        df = obj
        required_cols = {"order_id", "product", "quantity", "price"}
        if obj.empty:
            summary_text = "No data"
        elif required_cols.issubset(df.columns):
            total_price = df["price"].sum()
            total_orders = df["order_id"].nunique()
            summary_text = (
                "Order Summary\n"
                "-------------\n"
                f"Total orders: {total_orders}\n"
                f"Total price: {total_price}\n\n"
                "Preview:\n"
                f"{df[list(required_cols)].head().to_string(index=False)}"
            )
        else:
            summary_text = (
                    "CSV structure not recognized.\n\n"
                    "Preview of data:\n"
                    f"{df.head().to_string(index=False)}"
                )
    elif isinstance(obj, list):
        # summary_text = obj[0].replace("\n", " ")

        summary_text = " ".join(obj[0].split())
        if not summary_text.strip():
            summary_text = "No readable text found in PDF."


    else:
        raise TypeError("Object is not a DataFrame or a list")
    return summary_text

def clean_dataframe(df):
    """
    Cleans dataframe for invoice processing:
    - Keeps numeric operations safe
    - Preserves missing text info
    """

    df.columns = df.columns.str.strip()
    df = df.dropna(how="all")

    # numeric safety
    if "price" in df.columns:
        df["price"] = pd.to_numeric(df["price"], errors="coerce").fillna(0)

    if "quantity" in df.columns:
        df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(0)

    # text safety
    if "product" in df.columns:
        df["product"] = df["product"].fillna("No data")

    return df


def send_email(smtp_server, smtp_port, sender_email,
                    sender_password, receiver_email, subject, body, attachment_path):

    """
    Sends an email with optional file attachment.

    This function handles SMTP connection, authentication,
    and sends an email containing a text body and optional file attachment.

    Note:
        Requires valid SMTP credentials (e.g. app password for Gmail).
        Uses TLS encryption for secure communication.

    Args:
        smtp_server (str): SMTP server address
        smtp_port (int): SMTP server port
        sender_email (str): Email sender address
        sender_password (str): Email sender password - app password for gmail
        receiver_email (str): Recipient email address.
        subject (str): Email subject line.
        body (str): Email body content.
        attachment_path (str): Path to file to attach.

    Returns:
        None
    """

    try:
        # Validate folder path
        folder = Path(attachment_path)
        if not folder.exists() or not folder.is_dir():
            raise FileNotFoundError(f"Folder not found {attachment_path}")
        # Create the email container
        msg = MIMEMultipart()
        msg["From"] = sender_email
        msg["To"] = receiver_email
        msg["Subject"] = subject
        # Attach the email body
        msg.attach(MIMEText(body, "plain"))
        # Attach all files from the folder
        for file_path in folder.iterdir():
            if file_path.is_file():
                with open(file_path, "rb") as file:
                    part = MIMEBase("application", "octet-stream")
                    part.set_payload(file.read())
                encoders.encode_base64(part)
                part.add_header("Content-Disposition", "attachment; filename= {}".format(file_path.name))
                msg.attach(part)
        # Connect to SMTP server and send email
        with smtplib.SMTP(smtp_server, smtp_port) as smtp:
            smtp.starttls()
            smtp.login(sender_email, sender_password)
            smtp.send_message(msg)
        print("Email sent successfully")
    except Exception as e:
        print(f"Error in sending email: {e}")


def check_file(folder_path):
    """
       Validates the number of files in a given directory.

       This function ensures correct input conditions before processing:
           - 0 files → triggers manual entry flow
           - 1 file → valid processing
           - >1 files → raises error (only one file allowed)

       It also prints status messages for debugging.

       Args:
           folder_path (str): Path to directory containing invoice file.

       Returns:
           int: Number of files in directory.
       """
    files = [f for f in os.listdir(folder_path)
             if os.path.isfile(os.path.join(folder_path, f))]

    file_count = len(files)

    if file_count == 0:

        return file_count
    elif file_count > 1:
        print("More than one file found, please put only pdf or csv file in the directory")
        return file_count
    elif file_count == 1:
        return file_count
    return file_count


def load_csv_pdf(folder_path):

    """
    Loads a single invoice file from a directory and processes it.

    This is the main file-handling function of the system.

    Workflow:
        1. Calls check_file() to validate directory state
        2. If no file → triggers manual entry flow
        3. If one file → detects file type:
            - CSV → returns pandas DataFrame
            - PDF → returns extracted text as list
        4. If invalid or multiple files → raises error

    Supported formats:
        - .csv (structured data)
        - .pdf (unstructured text extraction)

    Args:
        folder_path (str): Directory containing invoice file.

    Returns:
        pandas.DataFrame or list:
            - DataFrame for CSV files
            - List of extracted text for PDF files

    Raises:
        ValueError: If more than one file is found.
        FileNotFoundError if there is no pdf or csv file.
    """
    returning = None
    while check_file("data_files") == 0:
        prompt = input("No file detected, do you want to manually create invoice or exit: Please press yes or any key to exit").lower()
        if prompt == "yes":
            manual_entry()
        else:
            break

    if check_file("data_files") == 0:
        returning = None
    elif check_file("data_files") == 1:
        path = ""
        for directory, subdirectory, files in os.walk(folder_path):
            path = f"{directory}/{files[0]}"
        if path.lower().endswith(".csv"):
            df = pd.read_csv(path)
            df = clean_dataframe(df)
            returning = df

        elif path.lower().endswith(".pdf"):
            reader = PdfReader(path)
            texts = []
            for page in reader.pages:
                texts.append(page.extract_text())
            returning = texts

        else:
            raise FileNotFoundError("Invalid file type. Please put pdf or csv file in the directory.")

    elif check_file("data_files") > 1:
        raise ValueError("Please enter only one pdf or csv file in the directory")
    return returning