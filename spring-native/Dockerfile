# Stage 1: Build Native Executable
FROM ghcr.io/graalvm/native-image-community:25-ol9 AS builder
WORKDIR /build

RUN microdnf install -y tar gzip unzip && microdnf clean all

COPY mvnw pom.xml ./
COPY .mvn .mvn
RUN sed -i 's/\r$//' mvnw && chmod +x mvnw \
    && ./mvnw -B -Pnative dependency:resolve dependency:resolve-plugins

COPY src src
RUN ./mvnw -B -Pnative native:compile -DskipTests

# Stage 2: Runtime
FROM debian:12-slim AS runtime
WORKDIR /app

RUN groupadd --system spring && useradd --system --gid spring spring
USER spring:spring

COPY --from=builder /build/target/spring-native /app/spring-native

EXPOSE 8080
ENTRYPOINT ["/app/spring-native"]
