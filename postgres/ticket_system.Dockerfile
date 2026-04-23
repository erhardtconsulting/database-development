FROM docker.io/library/postgres:17.9@sha256:b994732fcf33f73776c65d3a5bf1f80c00120ba5007e8ab90307b1a743c1fc16

ENV POSTGRES_DB=ticket_system
ENV POSTGRES_USER=ticket_user
ENV POSTGRES_PASSWORD=ticket_user

COPY ./sql/ticket_system/0-schema.sql /docker-entrypoint-initdb.d/0-schema.sql
COPY ./sql/ticket_system/1-data.sql /docker-entrypoint-initdb.d/1-data.sql
