import requests

TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3Nzc3MDcxNDUsImV4cF9ucyI6MTM0ODg5ODQ1LCJpYXQiOjE3NzcxMDIzNDUsInJvbGVzIjpbImFkbWluIl0sInR5cGUiOjAsInVzZXIiOiJhZG1pbiIsInVzZXJJRCI6IjAwMDAwMDAwLTAwMDAtMDAwMC0wMDAwLTAwMDAwMDAwMDAwMCIsInVzZXJUeXBlIjowfQ.roSZ1foCBBKHeX148H_lffl7d2h_IeWh5_JxtTT_uRY"

class SvacerClient:
    def __init__(self, host, user, password):
        """
        Initialize the Svacer client        
        """
        self.host = host
        self.user = user
        self.password = password
        self.token = None
        self.auth_header = None
        self.session = requests.Session()  # Use session for connection pooling
        self.set_auth_token()
    
    def set_auth_token(self):
        """
        Get authorization token using /api/public/login and setup in session
        """
        # try:
        #     response = requests.post(
        #         url=f"{self.host}/api/public/login",
        #         json={
        #             "login":self.user,
        #             "password":self.password,
        #         },
        #         verify=False
        #     )
        #     response.raise_for_status()  # Raise an exception for bad status codes            
        #     body = response.json()
        #     self.token = body["token"]
        #     self.auth_header = {'Authorization': f'Bearer {self.token}'}
            
        #     # Set the authorization header in the session
        #     self.session.headers.update(self.auth_header)
        # except requests.exceptions.RequestException as e:
        #     raise Exception(f"Failed to get authentication token: {e}")
        # except KeyError as e:
        #     raise Exception(f"Token not found in response: {e}")

        self.token = TOKEN
        self.auth_header = {'Authorization': f'Bearer {self.token}'}
            
        # Set the authorization header in the session
        self.session.headers.update(self.auth_header)
            
        return self.token
            
    
    def post(self, endpoint, data=None, json=None, **kwargs):
        """
        Make a POST request to the API

        """
        if self.auth_header is None:
            raise Exception("No authentication token available. Call get_auth_token() first.")
        
        url = f"{self.host}{endpoint}"
        
        try:
            response = self.session.post(
                url, 
                data=data, 
                json=json, 
                verify=False,
                **kwargs
            )
            if not response.ok:
                raise Exception(
                    f"POST {url} → HTTP {response.status_code}: {response.text}"
                )
            return response
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"POST request failed: {e}")
    
    def get(self, endpoint, params=None, **kwargs):
        """
        Make a GET request to the API
  
        """
        if self.auth_header is None:
            raise Exception("No authentication token available. Call get_auth_token() first.")
        
        url = f"{self.host}{endpoint}"
        
        try:
            response = self.session.get(
                url, 
                params=params, 
                verify=False,
                **kwargs
            )
            response.raise_for_status()
            return response
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"GET request failed: {e}")