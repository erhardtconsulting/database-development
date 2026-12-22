FROM docker.io/library/postgres:19.0@sha256:a3b48114862b375a73475637947e96ac529f8833eb805f85e9b3c7257e5f03e8

ENV POSTGRES_DB=ticket_system
ENV POSTGRES_USER=ticket_user
ENV POSTGRES_PASSWORD=ticket_user

COPY ./sql/ticket_system/0-schema.sql /docker-entrypoint-initdb.d/0-schema.sql
COPY ./sql/ticket_system/1-data.sql /docker-entrypoint-initdb.d/1-data.sql
