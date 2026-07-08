import { Injectable, Logger } from '@nestjs/common';
import { PrismaService } from '../prisma/prisma.service';
import { CreateUserDto } from './dto/createUser.dto';

@Injectable()
export class UsersService {
  private readonly logger = new Logger(UsersService.name);
  constructor(private prisma: PrismaService) {}
  async findAll() {
    try {
      return await this.prisma.user.findMany();
    } catch (error) {
      this.logger.error(error);
    }
  }

  async create(user: CreateUserDto) {
    try {
      return await this.prisma.user.create({
        data: user,
      });
    } catch (err) {
      this.logger.error(err);
    }
  }

  async findUnique(login: string) {
    try {
      return await this.prisma.user.findUnique({
        where: {
          login,
        },
      });
    } catch (err) {
      this.logger.error(`Error finding unique User with login ${login}`, err);
    }
  }
}
