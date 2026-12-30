# Warning this will delete all data in the database!  

To reset the database when developing locally in your container run the following command from the directory with the docker-compose file:  

```
docker compose exec -T postgres_db psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1 < ./backend-remote/utils/resetdb.sql && \
docker compose exec -T postgres_db psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1 < ./db/init.sql
```

To reset the deployed production database run the following command from the directory with the docker-compose.prod.yml file on the server:  

```
set -a && source .env && set +a && \
docker compose -f docker-compose.prod.yml exec -T postgres_db psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1 < ./backend-remote/utils/resetdb.sql && \
docker compose -f docker-compose.prod.yml exec -T postgres_db psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1 < ./db/init.sql
```



