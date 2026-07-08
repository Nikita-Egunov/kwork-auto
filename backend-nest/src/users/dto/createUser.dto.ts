import { ApiProperty } from '@nestjs/swagger';
import { IsNotEmpty, IsString } from 'class-validator';

export class CreateUserDto {
  @ApiProperty({
    description: 'login',
    example: 'login',
  })
  @IsString()
  @IsNotEmpty()
  login!: string;
  @ApiProperty({
    description: 'pass',
    example: 'pass',
  })
  @IsString()
  @IsNotEmpty()
  password!: string;
  @IsString()
  @IsNotEmpty()
  csrfUserToken!: string;
  @IsString()
  @IsNotEmpty()
  rorssqihek!: string;
}
