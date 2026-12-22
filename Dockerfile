FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /src
COPY pom.xml .
COPY src src
RUN mvn -B -ntp clean package

FROM eclipse-temurin:17-jre
WORKDIR /app
COPY --from=build /src/target/shipment-batches.jar /app/shipment-batches.jar
USER 10001:10001
ENTRYPOINT ["java","-jar","/app/shipment-batches.jar"]
