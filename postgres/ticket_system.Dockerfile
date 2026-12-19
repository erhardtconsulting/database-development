FROM docker.io/library/postgres:17.12@sha256:1b1eb5b6a5814539681da4115da7c68dba070af277f94e0a771b05d3b2ff4b3a

ENV POSTGRES_DB=ticket_system
ENV POSTGRES_USER=ticket_user
ENV POSTGRES_PASSWORD=ticket_user

COPY ./sql/ticket_system/0-schema.sql /docker-entrypoint-initdb.d/0-schema.sql
COPY ./sql/ticket_system/1-data.sql /docker-entrypoint-initdb.d/1-data.sql
