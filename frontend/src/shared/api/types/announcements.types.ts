export interface AnnouncementsResponce {
  message: string;
  responses: number;
  disableRefresh: boolean;
  announcements: Announcement[];
}

export interface Announcement {
  id: number;
  cost: {
    min: number;
    max: number;
  };
  title: string;
  text: string;
  response: string;
}

export interface ActionRequest {
  id: number;
  approve: boolean;
  response?: string;
  price?: number;
}

export interface ActionResponce {
  message: string
}