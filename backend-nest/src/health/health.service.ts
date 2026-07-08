import { Injectable } from '@nestjs/common';
import { Response } from 'express';

@Injectable()
export class HealthService {
  check(res: Response) {
    return res.status(200);
  }
}
