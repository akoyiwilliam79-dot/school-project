import requests
from requests.auth import HTTPBasicAuth
import base64
import datetime

# Replace these with your actual sandbox credentials
class MpesaC2bCredential:
    consumer_key = '3taMrshNrIEGA8RxHUpXKRl5V4ITqwjzukdPWibV3YAP3UOV'
    consumer_secret = 'vfGaqjQNGoxX3zco7a1jxAw4AQLpWW4fqUDtciDcUd7hWf7ojAgOdtwFROUfZfGj'
    api_URL = 'https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials'


class LipanaMpesaPpassword:
    Business_short_code = "174379"  # replace with your shortcode
    Lipa_na_mpesa_online_passkey = "bfb279f2..."  # replace with your passkey

    @staticmethod
    def lipa_time():
        """Return current timestamp in the format YYYYMMDDHHMMSS"""
        return datetime.datetime.now().strftime('%Y%m%d%H%M%S')

    @property
    def decode_password(self):
        """Return base64 encoded password for STK push"""
        data_to_encode = f"{self.Business_short_code}{self.Lipa_na_mpesa_online_passkey}{self.lipa_time()}"
        encoded_string = base64.b64encode(data_to_encode.encode())
        return encoded_string.decode('utf-8')


class MpesaAccessToken:
    """Fetch M-Pesa access token on demand"""
    @staticmethod
    def get_access_token():
        try:
            r = requests.get(
                MpesaC2bCredential.api_URL,
                auth=HTTPBasicAuth(MpesaC2bCredential.consumer_key,
                                   MpesaC2bCredential.consumer_secret),
                timeout=10
            )
            mpesa_access_token = r.json()
            return mpesa_access_token.get("access_token")
        except Exception as e:
            print("MPESA TOKEN ERROR:", e)
            return None