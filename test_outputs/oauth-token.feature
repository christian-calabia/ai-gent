Feature: OAuth 2.0 Token Retrieval for IKEA Checkout API

Scenario: Get OAuth Token
  # OAuth 2.0 Configuration - Retrieved from environment variables
  * def tokenUrl = java.lang.System.getenv('OAUTH_TOKEN_URL')
  * def clientId = java.lang.System.getenv('OAUTH_CLIENT_ID')
  * def clientSecret = java.lang.System.getenv('OAUTH_CLIENT_SECRET')
  * def scope = java.lang.System.getenv('OAUTH_SCOPE')
  
  # Get OAuth token
  Given url tokenUrl
  And form field grant_type = 'client_credentials'
  And form field client_id = clientId
  And form field client_secret = clientSecret
  And form field scope = scope
  When method post
  Then status 200
  And match response.access_token == '#string'
  * def access_token = response.access_token
