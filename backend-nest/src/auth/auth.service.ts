import {
  BadRequestException,
  Injectable,
  InternalServerErrorException,
  Logger,
  NotFoundException,
} from '@nestjs/common';
import { UserDto } from '../users/dto/user.dto';
import { UsersService } from '../users/users.service';
import { BrowserService } from '../browser/browser.service';
import { JwtService } from '@nestjs/jwt';
import { Browser } from 'playwright';
import { ConfigService } from '@nestjs/config';
import argon2 from 'argon2';
import { PrismaService } from '../prisma/prisma.service';

@Injectable()
export class AuthService {
  private kworkUrl: string;
  private logger = new Logger(AuthService.name);

  constructor(
    private readonly usersService: UsersService,
    private readonly browserService: BrowserService,
    private readonly jwtService: JwtService,
    private readonly configService: ConfigService,
    private readonly prismaService: PrismaService
  ) {
    this.kworkUrl = configService.getOrThrow('KWORK_URL');
  }

  async login(body: UserDto) {
    try {
      const browser = await this.browserService.getBrowser();
      const context = await browser.newContext();
      const page = await browser.newPage();

      const responsePromise = page.waitForEvent(
        'response',
        async (response) => {
          const url = response.url();
          const headers = response.headers();

          // 🎯 Ловим только ответы с Set-Cookie
          if (headers['set-cookie']) {
            this.logger.debug('🎯 Найден Set-Cookie в:', url);
            this.logger.debug('🍪 Cookies:', headers['set-cookie']);
            return true;
          }
          return false;
        }
      );

      await page.goto(this.kworkUrl);
      await page.click('.login-js');
      await page.fill(
        'input[placeholder="Электронная почта или логин"]',
        body.login
      );
      await page.fill('input[placeholder="Пароль"]', body.password);
      await page.click('.auth-form__button');

      await page.waitForURL('**/seller');
      this.logger.debug('Переход на страницу селлера завершён')
      await page.waitForLoadState('networkidle');

      this.logger.debug('Страница селлера загрузилась');

      const cookies = await context.cookies();

      this.logger.debug(cookies);

      const csrfUserToken = cookies.find(
        (c) => c.name === 'csrf_user_token'
      )?.value;
      const rorssqihek = cookies.find((c) => c.name === 'RORSSQIHEK')?.value;

      if (!rorssqihek || !csrfUserToken) {
        this.logger.error(`rorssqihek token: ${rorssqihek}`);
        this.logger.error(`csrfUserToken token: ${csrfUserToken}`);
        throw new Error('Tokens not found');
      }

      const hashedPassword = await argon2.hash(body.password);

      const user = await this.usersService.findUnique(body.login);

      if (!user) {
        await this.usersService.create({
          login: body.login,
          password: hashedPassword,
          csrfUserToken,
          rorssqihek,
        });
      } else {
        await this.prismaService.user.update({
          where: {
            login: body.login,
          },
          data: {
            csrfUserToken,
            rorssqihek,
          },
        });
      }

      // await this.browserService.closeAllPages();

      return {
        token: csrfUserToken,
      };
    } catch (error) {
      this.logger.error(`Error during auth: ${error}`);
      throw new InternalServerErrorException();
    }
  }
}
