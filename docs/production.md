Public IP for remote backend api: `147.182.140.202`
Domain name for remote backend api: `encoreapi.westinmathies.com`
Domain name/email address for email: `no-reply@encoremail.westinmathies.com`

The production containers are located in the file: docker-compose.prod.yml  
They require the following directories to be alongside the file:  
/backend-remote/  
/db/  
Also, the .env file must be created and filled in based on info in the example.env file.

1. To start create the directory in the droplet: `/opt/encore`  
2. Copy the following files and directories from the repo to that directory:  
	/backend-remote/  
	/db/  
	/docker-compose.prod.yml  
	/example.env  
3. Rename example.env to .env  
4. fill in the information in the .env file  
5. Start the containers with: `docker compose -f docker-compose.prod.yml --env-file .env up -d --build`  

To verify that it's running run the command:  
`docker compose -f docker-compose.prod.yml ps`  
It should show "encore_postgres" as "healthy" and "encore_backend_remote" as "Up"

Restart Docker remote server container only.  
1. Navigate to /opt/encore/  
2. run the following command:  
`docker compose -f /opt/encore/docker-compose.prod.yml --env-file /opt/encore/.env up -d --build --no-deps backend-remote`

