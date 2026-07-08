import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module';
import { DocumentBuilder, SwaggerModule } from '@nestjs/swagger';
import { Logger } from '@nestjs/common';

async function bootstrap() {
  const app = await NestFactory.create(AppModule, {
    logger: ['error', 'warn', 'debug', 'log'],
  });

  const logger = new Logger();

  const config = new DocumentBuilder()
    .setTitle('Kwork auto API')
    .setVersion('1.0')
    .build();

  const documentFactory = () => SwaggerModule.createDocument(app, config);
  SwaggerModule.setup('docs', app, documentFactory);

  app.setGlobalPrefix('api/v1');

  logger.log(
    `App started at: http://localhost:${process.env.PORT ?? 3000}/api/v1/`,
  );
  logger.log(`Swager: http://localhost:${process.env.PORT ?? 3000}/docs`);

  await app.listen(process.env.PORT ?? 3000);
}
bootstrap();
