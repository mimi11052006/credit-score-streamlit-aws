import os
import json
import boto3
import pandas as pd
import streamlit as st

# ---- KONFIGURASI -----------------------------------------------------
# Dibaca dari environment variable (di-set oleh systemd service di user-data.sh),
# dengan fallback ke default kalau dijalankan lokal / env var tidak ada.
REGION = os.environ.get("AWS_REGION", "us-east-1")
ENDPOINT_NAME = os.environ.get("ENDPOINT_NAME", "credit-score-endpoint")
# ------------------------------------------------------------------------

st.set_page_config(page_title="Credit Score Prediction", page_icon="💳")
st.title("💳 Credit Score Prediction")
st.write("Isi data nasabah di bawah untuk memprediksi kategori credit score.")

# boto3 otomatis pakai kredensial dari IAM role EC2 (LabInstanceProfile),
# tidak perlu access key / secret key manual.
runtime = boto3.client("sagemaker-runtime", region_name=REGION)

with st.form("prediction_form"):
    col1, col2 = st.columns(2)

    with col1:
        age = st.number_input("Age", min_value=18, max_value=100, value=32)
        occupation = st.text_input("Occupation", value="Doctor")
        annual_income = st.number_input("Annual Income", min_value=0.0, value=56125.5)
        monthly_inhand_salary = st.number_input("Monthly Inhand Salary", min_value=0.0, value=4875.13)
        num_bank_accounts = st.number_input("Num Bank Accounts", min_value=0, value=8)
        num_credit_card = st.number_input("Num Credit Card", min_value=0, value=3)
        interest_rate = st.number_input("Interest Rate", min_value=0, value=18)
        num_of_loan = st.number_input("Num of Loan", min_value=0, value=2)
        type_of_loan = st.text_input("Type of Loan", value="Credit-Builder Loan, and Mortgage Loan")
        delay_from_due_date = st.number_input("Delay from Due Date", min_value=0, value=30)
        num_of_delayed_payment = st.number_input("Num of Delayed Payment", min_value=0, value=14)
        changed_credit_limit = st.number_input("Changed Credit Limit", value=17.89)

    with col2:
        num_credit_inquiries = st.number_input("Num Credit Inquiries", min_value=0.0, value=4.0)
        credit_mix = st.selectbox("Credit Mix", ["Bad", "Standard", "Good"], index=1)
        outstanding_debt = st.number_input("Outstanding Debt", value=370.22)
        credit_utilization_ratio = st.number_input("Credit Utilization Ratio", value=32.01)
        credit_history_age = st.text_input("Credit History Age", value="28 Years and 10 Months")
        payment_of_min_amount = st.selectbox("Payment of Min Amount", ["Yes", "No"])
        total_emi_per_month = st.number_input("Total EMI per Month", value=81.82)
        amount_invested_monthly = st.number_input("Amount Invested Monthly", value=182.07)
        payment_behaviour = st.text_input(
            "Payment Behaviour", value="High_spent_Medium_value_payments"
        )
        monthly_balance = st.number_input("Monthly Balance", value=473.62)

    submitted = st.form_submit_button("Predict")

if submitted:
    payload = {
        "instances": [{
            "Age": age,
            "Occupation": occupation,
            "Annual_Income": annual_income,
            "Monthly_Inhand_Salary": monthly_inhand_salary,
            "Num_Bank_Accounts": num_bank_accounts,
            "Num_Credit_Card": num_credit_card,
            "Interest_Rate": interest_rate,
            "Num_of_Loan": num_of_loan,
            "Type_of_Loan": type_of_loan,
            "Delay_from_due_date": delay_from_due_date,
            "Num_of_Delayed_Payment": num_of_delayed_payment,
            "Changed_Credit_Limit": changed_credit_limit,
            "Num_Credit_Inquiries": num_credit_inquiries,
            "Credit_Mix": credit_mix,
            "Outstanding_Debt": outstanding_debt,
            "Credit_Utilization_Ratio": credit_utilization_ratio,
            "Credit_History_Age": credit_history_age,
            "Payment_of_Min_Amount": payment_of_min_amount,
            "Total_EMI_per_month": total_emi_per_month,
            "Amount_invested_monthly": amount_invested_monthly,
            "Payment_Behaviour": payment_behaviour,
            "Monthly_Balance": monthly_balance,
        }]
    }

    with st.spinner("Memanggil endpoint SageMaker..."):
        try:
            response = runtime.invoke_endpoint(
                EndpointName=ENDPOINT_NAME,
                ContentType="application/json",
                Accept="application/json",
                Body=json.dumps(payload),
            )
            result = json.loads(response["Body"].read().decode("utf-8"))
            st.success("Prediksi berhasil!")
            st.json(result)
        except Exception as e:
            st.error(f"Gagal memanggil endpoint: {e}")
