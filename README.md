AWS File Upload Web App

Project Overview

This project is a cloud-based file management web application developed for my Introduction to Cloud Computing course. The application allows users to upload, view, and delete files through a simple web interface.

The application is built using Python and Flask, hosted on Amazon EC2, and uses Amazon S3 for file storage.

Project Features

- Upload files directly to Amazon S3.
- Display a list of uploaded files.
- Delete files through the website.
- Limit upload requests to 5 MB.
- Secure access to S3 using an IAM role.
- Host the application on Amazon EC2.
- Automatically start and restart the application using systemd.

Technologies Used:

- Python 3.12
- Flask
- Boto3
- Amazon EC2
- Amazon S3
- AWS IAM
- Gunicorn
- Nginx
- Amazon Linux 2023
- GitHub

Application Architecture:

The user accesses the website through a web browser. Nginx receives the request on port 80 and forwards it to Gunicorn, which runs the Flask application. Flask communicates with Amazon S3 using Boto3 and the IAM role attached to the EC2 instance.

AWS Services:

Amazon S3

S3 is used to store and manage uploaded files.

- Bucket name: `jamshed-file-upload-app`
- Region: `us-east-1`
- Upload folder: `project-uploads/`

Amazon EC2

EC2 hosts the Flask application and makes it accessible through a web browser.

AWS IAM

IAM provides the EC2 instance with permission to access the S3 bucket without storing AWS access keys on the server.

Deployment Instructions

Step 1: Configure Amazon S3

Create an S3 bucket in the `us-east-1` region. Keep Block Public Access enabled and create a folder named `project-uploads`.

If using a different bucket name, update the `bucket_name` variable in `app.py`.

Step 2: Create an IAM Role

Create an IAM role for EC2 named `ec2-file-upload-s3-role`.

Add an inline policy that allows the following permissions:

- s3:ListBucket` for the project bucket.
- s3:PutObject` for the upload folder.
- s3:GetObject` for the upload folder.
- s3:DeleteObject` for the upload folder.

This limits the application's permissions to the resources it needs.

Step 3: Launch an EC2 Instance

Configure the EC2 instance with the following settings:

- AMI: Amazon Linux 2023
- Instance type: t3.micro
- Architecture: x86_64
- Region: us-east-1
- Storage: 8 GiB gp3
- IAM role: ec2-file-upload-s3-role
- Public IPv4 address: Enabled

Configure the security group to allow SSH (port 22) from your IP address only, and HTTP (port 80) from anywhere (0.0.0.0/0) so the website is publicly accessible.


Step 4: Connect to EC2

From your local computer, run:

chmod 400 file-upload-key.pem
ssh -i file-upload-key.pem ec2-user@your-public-ip


Verify IAM permissions and S3 access:


aws sts get-caller-identity
aws s3 ls s3://jamshed-file-upload-app/project-uploads/


Step 5: Install Required Software


sudo dnf install -y git python3.12 nginx


Step 6: Clone the Repository


cd ~
git clone https://github.com/James2032/AWS-File-Upload-App.git
cd AWS-File-Upload-App


Create a virtual environment and install dependencies:

python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt gunicorn

Step 7: Configure Gunicorn and systemd

Create the following service file:


sudo nano /etc/systemd/system/fileupload.service


Add the following configuration:


[Unit]
Description=Flask File Upload App (Gunicorn)
After=network.target

[Service]
User=ec2-user
WorkingDirectory=/home/ec2-user/AWS-File-Upload-App
Environment=AWS_REGION=us-east-1
ExecStart=/home/ec2-user/AWS-File-Upload-App/.venv/bin/gunicorn --workers 2 --bind 127.0.0.1:8000 app:app
Restart=always

[Install]
WantedBy=multi-user.target


Enable and start the service:


sudo systemctl daemon-reload
sudo systemctl enable --now fileupload
sudo systemctl status fileupload --no-pager


Step 8: Configure Nginx

Create the Nginx configuration file:


sudo nano /etc/nginx/conf.d/fileupload.conf


Add the following configuration, replacing `your-public-ip` with the EC2 public IP address:


server {
    listen 80;
    server_name _;
    client_max_body_size 6M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}


Test the configuration and start Nginx:


sudo nginx -t
sudo systemctl enable --now nginx
sudo systemctl restart nginx


Step 9: Access and Test the Application

Open the following address in a web browser:


http://your-public-ip


Test the application by uploading a file, verifying that it appears in S3, and deleting it through the website.

Security

The application uses an IAM role instead of hardcoded AWS credentials. The S3 bucket should remain private, and Gunicorn only listens on the local interface of the EC2 instance.

The application is intended for demonstration purposes. Since user authentication and HTTPS have not been implemented, access should remain restricted to trusted IP addresses, and only non-sensitive test files should be uploaded.


Resource Cleanup

After completing the demonstration, terminate the EC2 instance and remove unnecessary AWS resources to avoid additional charges. Check for remaining EBS volumes, stored S3 objects, and other billable resources.


Author

Jamshed Ismoilov

University of Nebraska Omaha

Computer Science

Introduction to Cloud Computing - Fall 2026

Individual Term Project

