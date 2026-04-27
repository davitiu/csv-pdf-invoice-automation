from utils import *

print("Welcome to csv/pdf invoice creator")

if __name__ == "__main__":
    while True:

        file_obj = load_csv_pdf("data_files")
        if check_file("data_files") == 0:
            break
        summary_text = create_summary(file_obj)
        if isinstance(file_obj, pd.DataFrame):
            df = clean_dataframe(file_obj)

        sender_email = input("Enter your email: ")
        sender_password = input("Enter your password (app password for gmail): ")
        receiver_email = input("Enter receiver email: ")
        subject = input("Enter subject: ")
        body = input("Enter body: ")
        body = body + "\n" + summary_text
        send_email(smtp_server = "smtp.gmail.com",
                   smtp_port=587, sender_email=sender_email,
                   sender_password=sender_password,
                   receiver_email=receiver_email,
                   subject=subject, body=body,
                   attachment_path="data_files")
        # exit
        ex = input("Press any key to exit...")
        if ex == "yes":
            break
        else:
            break




