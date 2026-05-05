# Logic + Understanding

1. Why do we separate schema and models?
- because we use schema for the data representation and validation, 
and we use models for the database representation.

2. What problem does dependency injection solve?
- Dependency injection helps to manage the dependencies of a class or function, making it easier to test and maintain the code. It allows us to decouple the components of our application, making it more modular and flexible.

3. How does FastAPI handle async requests internally?
- FastAPI uses the Starlette framework, which is built on top of ASGI (Asynchronous Server Gateway Interface). When a request is made to a FastAPI endpoint, it is handled asynchronously using Python's async/await syntax. This allows FastAPI to efficiently handle multiple requests concurrently without blocking the main thread.

4. Why is JWT stateless?
- JWT is stateless because it does not require the server to store any session information.

5. What are security risks of JWT?
- If the secret key is compromised, an attacker can generate valid tokens.
- Tokens can be intercepted and used by unauthorized parties.
- Expired tokens can still be used if not properly validated.

# Real-World Thinking

1. How would you design scalable API?
-  I would design a scalable API by implementing distributed database. I would also consider using microservices architecture to break down the application into smaller, manageable services that can be scaled independently.

2. How will you handle 1M users data?
- I will use a distributed database and implement sharding to handle the large amount of data.

3. How to optimize slow API?
-   I would first identify the bottleneck by profiling the API and analyzing the logs. Then, I would optimize the code, database queries, and consider implementing caching to improve performance.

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
