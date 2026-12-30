The backend container runs on the port specified in the .env file

## Endpoints

The basic endpoints are located in /backend-remote/server.js
When running in the docker container for local development the base url is: `https://localhost:[remoteBackendPortNumber]`

### GET Root endpoint /

Purpose: the root endpoint is simply a health check endpoint to tell if the backend server is correctly running.

Paramaters: None

Protected route: false

Return on success:  
	Status: 200  
	'Encore Remote Backend is running'

Return on fail:  
	No return, the remote backend isn't running to return anything.

### GET /health/postgresql

Purpose: this endpoint is a health check to determine if the backend is successfully connected to the PostgreSQL server and the database is running.

Paramaters: None

Protected route: false

Return on success:  
	Status: 200  
	{  
		success: true,  
		time: result.rows[0].now  
	}

Return on fail:  
	Status: 500  
	{  
		success: false,  
		error: err.message  
	}

### POST /auth/signup

Purpose: This endpoint allows a new user to sign up for an account and sends them a verification email.  
If the user account already exists, but has not been verified, a new verification email is sent.

Paramaters: None  
Body: firstName, lastName, email, password

Protected route: false

Return on success:  
	Status: 201  
	{  
		success: true,  
		message: 'User registered successfully. Please check your email for the verification code.',
		user: newUser.rows[0]
	}

Return on User already exists, but has not been verified:  
	status: 200  
	{  
		success: true,  
		message: 'Account already exists but is unverified. A new verification code has been sent to your email.'  
	}  

Return on user already exists, and has been verified:  
	Status: 409  
	{  
		success: false,
		message: 'User with this email already exists and is verified.'
	}

Return on missing body:  
	Status: 400  
	{  
		success: false,
		message: 'FirstName, LastName, Email and password are required.'
	}

Return on failed to send email:  
	status: 500  
	{  
		success: false,  
		message: 'Failed to send verification email, account was not created'
		error: errorMessage
	}

Return on failed to create user account:  
	status: 500  
	{  
		success: false,
		message: 'Internal server error during signup.',
		error: errorMessage
	}

### POST /auth/verify-email

Purpose: This endpoint allows a new user to verify their email and send back a JWT for instant log-in

Paramaters: None  
Body: email, verificationCode

Protected route: false

Return on success:  
	Status: 200  
	{  
		success: true,  
		message: 'Email verified successfully!',  
		token: JWT_token,  
		user: updatedUser.rows[0]  
	}

Return on missing body:  
	Status: 400  
	{  
		success: false,
		message: 'email and verificationCode are required.'
	}

Return on failed to find user:  
	status: 404  
	{  
		success: false,  
		error: 'User not found.'
	}

Return on user already verified:  
	status: 400  
	{  
		success: false,
		message: 'User is already verified.'
	}

Return on invald verification code:
	status: 400  
	{  
		success: false,
		message: 'Invalid verification code.'
	}

Return on failed to verify user:
	status: 500  
	{  
		success: false,
		message: 'Internal server error during email verification.'
		error: errorMessage
	}

### POST /auth/login

Purpose: This endpoint allows a user to log into their account

Paramaters: None  
Body: email, password

Protected route: false

Return on success:  
	Status: 200  
	{  
		success: true,  
		message: 'Logged in successfully',  
		token: JWT_token,  
		user: {
			userId: user_id
			firstName: user_firstName
			lastName: user_lastName
			email: user_email
			isVerified: true
		}
	}

Return on missing body:  
	Status: 400  
	{  
		success: false,
		message: 'email and password are required.'
	}

Return on invalid email or password:  
	status: 401  
	{  
		success: false,  
		message: 'Invalid email or password.'
	}

Return on unverified user:
	status: 403  
	{  
		success: false,
		message: 'Please verify your email before logging in.'
	}

Return on internal server error:
	status: 500  
	{  
		success: false,
		message: 'Internal server error during login',
		error: error.message
	}	

### POST /query ******************** INCOMPLETE ********************************

Purpose: This endpoint will take in the user's natural language query and send it to the AI for processing. The AI will then return refrence numbers to memories that best match the user's query then the remote backend will return a json object of json objects that contain the memories.

Paramaters: None  
Body: query

Protected route: true

Return on success:  
	Status: 200  
	{  
		"success": true,  
		"message": "Query recived successfully.",  
		"userId": 1,  
		"query": "[sent query]"  
	}  

Return on missing query:  
	Status: 400  
	{  
		success: false,  
		message: 'Query test is required.'  
	} 

Return on server error:  
	Status: 500  
	{  
		success: false,  
		message: 'Internal server error.',  
		error: error.message  
	}

### PUT /memory/:userId

Purpose: This endpoint will take in a user's id and memory details in the body and store that memory. This endpoint is good for storing memories that have already been analyzed by the AI, such as the user opts into remote storage but already has resolved memories from a past time they were already opted into remote storage

Paramaters: None
Body: memorytranscription, imagefilelocation, gpslongitude, gpslatitude, timecaptured, embedding

Protected route: true

Return on success:  
	Status: 201  
	{  
		"success": true,
		"message": "Memory inserted successfully.",
		"memory": {
		"memoryid": 3,
		"userid": 1
	}  

Return on unathorized:  
	Status: 403  
	{  
		"success": false,
		"message": "Access denied."
	}  

Return on invalid memoryVectorEmbedding:  
	Status: 400  
	{  
		success: false,
		message: `Embedding must contain exactly ${vectorDim} dimensions (received ${embedding.length}).`
	}

Return on missing memoryVectorEmbedding:  
	Status: 400  
	{  
		success: false,
		message: `Embedding must be an array of ${vectorDim} numbers or a pgvector string.`
	}

Return on server error:  
	Status: 500  
	{  
		success: false,  
		message: 'Internal server error.',  
		error: error.message  
	}

### GET /memory/:userId

Purpose: This endpoint will take in the user's id and fetch paginated memories for that user.

Paramaters: limit, offset
Body: None

Protected route: true

Return on success:  
	Status: 200  
	{  
		"success": true,
		"memories": [],
		"pagination": {
			"limit": 20,
			"offset": 0,
			"currentPage": 1,
			"totalItems": 0,
			"totalPages": 0,
			"hasNextPage": false,
			"hasPreviousPage": false
		}
	}  

Return on unathorized:  
	Status: 403  
	{  
		"success": false,
		"message": "Access denied."
	}  

Return on server error:  
	Status: 500  
	{  
		success: false,  
		message: 'Internal server error.',  
		error: error.message  
	}

### GET /memory/:userId/:memoryId

Purpose: This endpoint will take in the user's id and a memoryId and return details for that memory

Paramaters: limit, offset
Body: None

Protected route: true

Return on success:  
	Status: 200  
	{  
		"success": true,
		"memories": [],
		"pagination": {
			"limit": 20,
			"offset": 0,
			"currentPage": 1,
			"totalItems": 0,
			"totalPages": 0,
			"hasNextPage": false,
			"hasPreviousPage": false
		}
	}  

Return on unathorized:  
	Status: 403  
	{  
		"success": false,
		"message": "Access denied."
	}  

Return on server error:  
	Status: 500  
	{  
		success: false,  
		message: 'Internal server error.',  
		error: error.message  
	}

### DELETE /memory/:userId/:memoryId

Purpose: This endpoint takes in a user's id and a memory id, then deletes that memory for the user

Paramaters: None
Body: None

Protected route: true

Return on success:  
	Status: 200  
	{  
		"success": true,
		"message": "Memory deleted successfully."
	}  

Return on unathorized:  
	Status: 403  
	{  
		"success": false,
		"message": "Access denied."
	}  

Return on server error:  
	Status: 500  
	{  
		success: false,  
		message: 'Internal server error.',  
		error: error.message  
	}

### DELETE /account/:userId

Purpose: This endpoint takes in a user's id and deletes all the users memories and their account

Paramaters: None
Body: None

Protected route: true

Return on success:  
	Status: 200  
	{  
		success: true,
		memories: deleteMemoryResult.rows,
		userId: deleteUserResult.rows[0].userid,
		message: 'account deleted successfully.'
	}  

Return on unathorized:  
	Status: 403  
	{  
		"success": false,
		"message": "Access denied."
	}  

Return on server error:  
	Status: 500  
	{  
		success: false,  
		message: 'Internal server error.',  
		error: error.message  
	}

### POST /query/retriever/:userId

Purpose: This endpoint takes in a user's id, a value of k, and a embedded vector

Paramaters: None
Body:  
{  
	"k": 1,  
	"queryVector": [{array of x numbers}]  
}  

Protected route: true

Return on success:  
	Status: 200  
	{  
		"success": true,
		"userId": 1,
		"k": 1,
		"count": 1,
		"memories": [{
			"memoryid": 1,
			"userid": 1,
			"audiotranscription": "Discussed Senior Design API routes and Docker setup.",
			"imagefilelocation": "/uploads/memories/img_101.jpg",
			"gpslongitude": "-81.20005600",
			"gpslatitude": "28.60242700",
			"timecaptured": "2026-11-23T17:30:00.000Z",
			"distance": 0.9248846811386489
		}]
	}

Return on user not found based on JWT:  
	Status: 400  
	{  
		"success": false,
		"message": "user not found."
	}

Return on unathorized due to not being called by our AI:  
	Status: 403  
	{  
		"success": false,
		"message": "Access denied, must be AI."
	}  

Return on requested user not found:  
	Status: 404  
	{  
		success: false,
		message: 'Invalid userId.'
	}

Return on invalid value of k:
	Status: 400  
	{  
		success: false,
		message: 'paramater k must be a positive integer.'
	}

Return on invalid queryVector:  
	Status: 400  
	{  
		success: false,
		message: `queryVector must be an array of ${vectorDim} finite numbers (received length ${queryVector.length}).`
	}

Return on missing queryVector:  
	Status: 400  
	{  
		success: false,
		message: `queryVector is required and must be ${vectorDim}-element number array.`	
	}

Return on server error:  
	Status: 500  
	{  
		success: false,  
		message: 'Internal server error.',  
		error: error.message  
	}

