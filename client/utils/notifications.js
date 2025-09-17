import * as Notifications from 'expo-notifications';

export async function ensureNotificationPermission() {
  const settings = await Notifications.getPermissionsAsync();
  if (settings.status !== 'granted') {
    const res = await Notifications.requestPermissionsAsync();
    return res.status === 'granted';
  }
  return true;
}

export async function alertNow(text) {
  await Notifications.scheduleNotificationAsync({
    content: { title: 'Trade Alert', body: text },
    trigger: null, // immediate
  });
}
