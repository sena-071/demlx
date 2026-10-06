import { useSyncExternalStore } from 'react';
import { noticeStore } from '@/services/notifications';
import type { Notice } from '@/types';

/** Every notice the learner has, newest handling left to the caller. */
export function useNotices(): Notice[] {
  return useSyncExternalStore(noticeStore.subscribe, noticeStore.get, noticeStore.get);
}
