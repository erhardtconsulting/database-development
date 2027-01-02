FROM docker.io/library/postgres:17.12@sha256:00bac32e99d4924150fa2a55aa5ae7ef0cea493b04f9484af55219ca20152a57

ENV POSTGRES_DB=ticket_system
ENV POSTGRES_USER=ticket_user
ENV POSTGRES_PASSWORD=ticket_user

COPY ./sql/ticket_system/0-schema.sql /docker-entrypoint-initdb.d/0-schema.sql
COPY ./sql/ticket_system/1-data.sql /docker-entrypoint-initdb.d/1-data.sql
