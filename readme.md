1. Why do we separate schema and models?
- because we use schema for the data representation and validation, 
and we use models for the database representation.

2. What problem does dependency injection solve?

3. How does FastAPI handle async requests internally?

4. Why is JWT stateless?
- JWT is stateless because it does not require the server to store any session information.
4. What are security risks of JWT?
- If the secret key is compromised, an attacker can generate valid tokens.
- Tokens can be intercepted and used by unauthorized parties.
- Expired tokens can still be used if not properly validated.

# Real-World Thinking
1. How would you design scalable API?
- 
2. How will you handle 1M users data?
- I will use a distributed database and implement sharding to handle the large amount of data.
3. How to optimize slow API?
- 
4. What will you log in production?
- I will log the error messages, stack traces, and any relevant information that can help in debugging the issues.

# Debugging Questions

1. API returning 500 error – how will you debug?
- check the logs for the error message and stack trace
2. Database connection failing – steps?
- check the database credentials and connection string
- verify that the database server is running
- check the network connectivity between the application and the database server
3. JWT not working – possible reasons?
- incorrect secret key
- expired token
- incorrect token format
