FROM docker.io/library/postgres:17.9@sha256:2a0d0fe14825b0939f78a8cad5cd4e6aa68bf94d0e5dd96e24b6d23af4315545

ENV POSTGRES_DB=ticket_system
ENV POSTGRES_USER=ticket_user
ENV POSTGRES_PASSWORD=ticket_user

COPY ./sql/ticket_system/0-schema.sql /docker-entrypoint-initdb.d/0-schema.sql
COPY ./sql/ticket_system/1-data.sql /docker-entrypoint-initdb.d/1-data.sql
