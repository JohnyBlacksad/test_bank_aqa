from enum import StrEnum


class AllureStory(StrEnum):
    LOGIN = "User & Admin Login"
    ADMIN_ACCESS_CONTROL = "Admin access control"
    USER_CREATION = "User Creation & Validation"
    USER_LISTING = "Users Listing"
    USER_DELETION = "User Deletion & Cascade Cleanup"
    ACCOUNT_CREATION = "Bank Account Creation & Limits"
    ACCOUNT_DEPOSIT = "Account Deposit & Boundaries"
    ACCOUNT_TRANSFER = "Internal & External Transfers"
    TRANSACTION_HISTORY = "Transaction History Verification"
    CREDIT_REQUEST = "Credit Request & Eligibility"
    CREDIT_REPAYMENT = "Full Credit Repayment"
    CREDIT_HISTORY = "Credit History Verification"
