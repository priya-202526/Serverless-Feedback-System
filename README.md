# ☁️ Serverless Feedback System on AWS

A cloud-based serverless feedback collection application built using **AWS Lambda, Amazon API Gateway, Amazon DynamoDB, Amazon S3, Amazon CloudFront, and Amazon SES**. The application allows users to submit feedback with optional PDF attachments, securely stores feedback data, uploads documents to S3, and sends email notifications to the administrator.

The project also includes an automated CI/CD pipeline using GitHub Actions to deploy frontend updates to Amazon S3 and invalidate the CloudFront cache.

## 🚀 Project Overview

Traditional feedback applications require backend servers to process submissions, manage storage, and send notifications.

This project implements a serverless architecture using AWS managed services to simplify infrastructure management, improve scalability, and automate deployment.

Users can access the feedback form through a web interface, enter their details, submit feedback, and optionally attach a PDF document. AWS Lambda processes the request and integrates with DynamoDB, S3, and SES.

## ✨ Key Features

- **Feedback Submission:** Collects user name, email address, and feedback messages through a web form.
- **PDF File Upload:** Supports optional PDF attachments.
- **Serverless Backend:** Processes feedback using AWS Lambda and Python.
- **REST API Integration:** Uses Amazon API Gateway to receive feedback submissions.
- **Database Storage:** Stores feedback records in Amazon DynamoDB.
- **Secure File Storage:** Uploads PDF attachments to a private Amazon S3 bucket.
- **Email Notifications:** Sends administrator notifications using Amazon SES.
- **Content Delivery:** Uses Amazon CloudFront to distribute the frontend.
- **Automated CI/CD:** Uses GitHub Actions to deploy frontend changes automatically.
- **Cache Invalidation:** Updates CloudFront content after successful deployment.

## 🏗️ AWS Architecture

The application follows a serverless, event-driven architecture using AWS managed services.

### Architecture Diagram

```mermaid
flowchart TB
    U["User"] --> CF["Amazon CloudFront"]
    CF --> S3WEB["Amazon S3<br/>Frontend Hosting"]
    
    U --> F["Feedback Form<br/>HTML + JavaScript"]
    F -->|"POST /submit"| API["Amazon API Gateway"]
    
    API --> L["AWS Lambda<br/>Python"]
    
    L -->|"Store feedback"| DDB[("Amazon DynamoDB")]
    L -->|"Upload PDF"| S3FILE["Amazon S3<br/>Private File Storage"]
    L -->|"Send notification"| SES["Amazon SES"]
    
    SES --> ADMIN["Administrator Email"]
    
    G["GitHub Repository"] --> GA["GitHub Actions"]
    GA -->|"Deploy frontend"| S3WEB
    GA -->|"Invalidate cache"| CF
    
    IAM["AWS IAM Roles"] -.-> L
    IAM -.-> GA
```

### Architecture Workflow

**1. Frontend Access**
- Users access the feedback application through Amazon CloudFront.
- The frontend HTML, CSS, and JavaScript files are hosted in Amazon S3.
- CloudFront delivers the frontend content to users.

**2. Feedback Submission**
- Users enter their name, email address, and feedback message.
- Users can optionally attach a PDF document.
- JavaScript sends the feedback data to the API Gateway endpoint.

**3. API Gateway Integration**
- Amazon API Gateway exposes the REST API endpoint.
- The POST `/submit` request is integrated with AWS Lambda.
- CORS is configured to allow frontend API requests.

**4. AWS Lambda Processing**
- The Python Lambda function receives the feedback request.
- Processes the submitted information.
- Stores feedback details in DynamoDB.
- Uploads optional PDF attachments to Amazon S3.
- Sends an email notification using Amazon SES.

**5. Data Storage**
- Amazon DynamoDB stores feedback records.
- Amazon S3 stores uploaded PDF documents privately.

**6. Email Notification**
- Amazon SES sends an email notification to the administrator after feedback processing.

**7. Automated CI/CD**
- Developers push frontend changes to the GitHub repository.
- GitHub Actions automatically starts the deployment workflow.
- Updated frontend files are synchronized with the S3 hosting bucket.
- CloudFront cache invalidation makes the latest frontend content available.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| AWS Lambda | Serverless backend processing |
| Amazon API Gateway | REST API endpoint |
| Amazon DynamoDB | Feedback data storage |
| Amazon S3 | Frontend hosting and PDF storage |
| Amazon CloudFront | Content delivery network |
| Amazon SES | Email notifications |
| AWS IAM | Access control and permissions |
| Python | Backend development |
| Boto3 | AWS SDK for Python |
| HTML, CSS, JavaScript | Frontend development |
| Git & GitHub | Version control |
| GitHub Actions | CI/CD automation |

## 📂 Project Structure

```text
Serverless-Feedback-System/
│
├── .github/
│   └── workflows/
│       └── deploy.yml
│
├── frontend/
│   └── index.html
│
├── lambda/
│   └── submit_feedback.py
│
└── README.md
```

### Folder Description

| File / Folder | Description |
|---|---|
| `frontend/` | Contains the feedback application frontend |
| `frontend/index.html` | Feedback form interface |
| `lambda/` | Contains backend Lambda source code |
| `lambda/submit_feedback.py` | Processes submissions, stores data, uploads PDFs, and sends email notifications |
| `.github/workflows/` | Contains GitHub Actions workflow configuration |
| `deploy.yml` | Automates frontend deployment to S3 and CloudFront |

## ⚙️ AWS Configuration

### 1. Amazon S3

Create the required S3 buckets:

- Frontend hosting bucket.
- Private PDF storage bucket.

Configure appropriate bucket permissions and enable public access blocking for private file storage. Configure the frontend bucket for access through CloudFront.

### 2. Amazon DynamoDB

Create a DynamoDB table:

- **Table Name:** `Feedback-Kobina`
- **Partition Key:** `feedback_id`
- **Key Type:** String

The table stores submitted feedback records.

### 3. AWS Lambda

Create a Lambda function using Python.

**Function:** `submit_feedback`

Responsibilities:
- Receive feedback requests from API Gateway.
- Process form data.
- Store feedback in DynamoDB.
- Upload PDF attachments to S3.
- Send administrator notifications through SES.

Configure the required environment variables and IAM execution permissions.

### 4. Amazon API Gateway

Create a REST API.

- Configure the POST `/submit` endpoint.
- Integrate the endpoint with the Lambda function.
- Enable CORS for POST and OPTIONS requests.
- Deploy the API to a stage.

### 5. Amazon SES

- Verify the administrator email address.
- Configure the verified sender identity.
- Grant the Lambda execution role permission to send emails.
- Ensure the SES account is authorized to send to the intended recipient.

### 6. Amazon CloudFront

- Create a CloudFront distribution.
- Configure the frontend S3 bucket as the origin.
- Enable HTTPS delivery.
- Configure the appropriate origin access permissions.

## 🔄 CI/CD Pipeline Using GitHub Actions

This project uses GitHub Actions to automate frontend deployment.

### Deployment Workflow

1. Developer pushes code changes to the GitHub `main` branch.
2. GitHub Actions detects the push event.
3. The deployment workflow starts automatically.
4. AWS credentials are configured using GitHub Secrets.
5. Frontend files are synchronized with the S3 bucket.
6. CloudFront cache invalidation is triggered.
7. The updated application becomes available through CloudFront.

### Required GitHub Secrets

Configure the following secrets in your GitHub repository:

| Secret Name | Description |
|---|---|
| `AWS_ACCESS_KEY_ID` | AWS access key |
| `AWS_SECRET_ACCESS_KEY` | AWS secret access key |
| `AWS_REGION` | AWS deployment region |
| `S3_BUCKET` | Frontend S3 bucket name |
| `CLOUDFRONT_DIST_ID` | CloudFront distribution ID |

**Note:** Store credentials securely in GitHub Secrets. For production environments, prefer GitHub Actions OIDC with an IAM role instead of long-lived access keys.

## 🚀 Deployment Steps

1. Clone the GitHub repository.
2. Create the frontend and private file storage S3 buckets.
3. Create the DynamoDB feedback table.
4. Configure Amazon SES and verify the email identity.
5. Create the Python Lambda function.
6. Upload and configure `submit_feedback.py`.
7. Configure the Lambda IAM execution role.
8. Create the API Gateway REST API.
9. Integrate API Gateway with Lambda.
10. Configure the CloudFront distribution for frontend delivery.
11. Configure GitHub repository secrets.
12. Set up the GitHub Actions deployment workflow.
13. Push changes to the main branch.
14. Verify frontend deployment and test feedback submission.

## 🔐 Security Considerations

- Use IAM roles with least-privilege permissions.
- Keep uploaded PDF documents in a private S3 bucket.
- Do not hardcode AWS credentials in source code.
- Store deployment credentials in GitHub Secrets or use OIDC.
- Enable HTTPS through CloudFront.
- Validate submitted feedback and uploaded file types.
- Configure appropriate CORS policies.
- Avoid logging sensitive user information.

## 🎯 Project Objectives

- Develop a serverless feedback collection application.
- Integrate multiple AWS services into a single workflow.
- Store feedback information and uploaded documents securely.
- Automate administrator email notifications.
- Implement automated frontend deployment using GitHub Actions.
- Understand cloud-native architecture and CI/CD concepts.

## 📚 Skills Demonstrated

- AWS Cloud Services Integration
- Serverless Application Development
- REST API Development
- Python Backend Development
- NoSQL Database Management
- Cloud Storage Management
- Email Notification Automation
- CI/CD Pipeline Implementation
- GitHub Actions Automation
- Cloud Security and IAM
