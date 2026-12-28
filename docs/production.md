Public IP: `147.182.140.202`
Domain name: `encore.westinmathies.com`

To start the production containers ssh into the droplet, (`deploy@encore.westinmathies.com`) navigate to the directory: `/opt/encore` and run the following:  
`docker compose -f docker-compose.prod.yml --env-file .env up -d --build`

To verify that it's running run the command:  
`docker compose -f docker-compose.prod.yml ps`  
It should show "encore_postgres" as "healthy" and "encore_backend_remote" as "Up"

Restart Docker remote server.  
1. Navigate to /opt/encore/  
2. run the following command:  
`docker compose -f /opt/encore/docker-compose.prod.yml --env-file /opt/encore/.env up -d --build --no-deps backend-remote`

