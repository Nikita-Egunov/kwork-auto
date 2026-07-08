import { ApiProperty } from '@nestjs/swagger';
import { IsNotEmpty, IsString } from 'class-validator';

export class UserDto {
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
}
