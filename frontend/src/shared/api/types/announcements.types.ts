export interface AnnouncementsResponce {
  message: string;
  responses: number;
  disableRefresh: boolean;
  announcements: Announcement[];
}

export interface Announcement {
  id: number;
  cost: number;
  title: string;
  text: string;
  response: string;
}

export interface ActionRequest {
  id: number;
  appruve: boolean;
  response?: string;
}

export interface ActionResponce {
  message: string
}