FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /app
COPY pom.xml .
COPY src ./src
RUN mvn -q -DskipTests package

FROM tomcat:10.1-jdk17-temurin
COPY --from=build /app/target/medibook-18.war /usr/local/tomcat/webapps/
