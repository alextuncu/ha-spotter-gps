# Spotter GPS for Home Assistant

Shows your Spotter GPS watch in Home Assistant: where it is, its battery, and a button to ask for a fresh position.

> **Unofficial.** This project is not made, approved or supported by Spotter. It uses the same private calls as the Spotter web app. Spotter can change them at any time, and this integration would then stop working. Check that Spotter's terms allow this before you use it. "Spotter" is a name of Spotter B.V., used here only to say which watch this works with.

Tested with one account and one watch on Home Assistant 2026.12.3 and 2026.12.4.

## What you get

For each watch on your account:

| Entity | What it does |
|---|---|
| Device tracker | Position, battery and the time the watch measured it (`last_seen`) |
| Battery sensor | Battery percentage |
| **Locate now** button | Asks the watch for a fresh position |

## Before you start

- A Spotter account that already shows your watch at <https://my.spottergps.com>.
- A way to copy files into your Home Assistant `config` folder, such as the Samba or SSH add-on.

## Install

1. Back up Home Assistant.
2. Copy the folder `custom_components/spotter` into `config/custom_components/`.
3. Restart Home Assistant.
4. Go to **Settings → Devices & services → Add integration** and choose **Spotter GPS**.
5. Enter your Spotter email and password.

**You should see** one device for each watch on your account.

**If it does not work**

| What you see | What to do |
|---|---|
| Spotter GPS is not in the list | Check the path is `config/custom_components/spotter/manifest.json`, restart, then reload the browser page. |
| "Spotter rejected the email or password" | Try the same details at <https://my.spottergps.com>. |
| "Could not reach Spotter" | Check the internet connection and try again later. Spotter may also have changed its service. |

## How fresh is the position?

Two settings add up:

- **The watch** sends its position every 3, 10, 30 or 60 minutes. You choose this in Spotter. A shorter time uses more battery.
- **Home Assistant** asks Spotter every 3 minutes.

**Locate now** asks the watch straight away, then Home Assistant checks again after 30 and 90 seconds. You can press it once every 3 minutes. Each press uses watch battery.

## Show the watch on a person

Go to **Settings → People**, pick the person and add the watch's device tracker. Maps and integrations that follow people can then use it.

## Privacy and security

- Your password is used once to sign in and is **not stored**. Home Assistant keeps your email address and a sign-in token. Treat your Home Assistant backups as private.
- Positions are saved in your Home Assistant history.
- Only track someone who knows about it and agrees, or a child you are responsible for. Follow the law where you live.

## Remove

1. Delete the integration in **Settings → Devices & services**.
2. Delete `config/custom_components/spotter`.
3. Restart Home Assistant.

## FAQ

**Does it change anything on the watch?** No. Only **Locate now** sends a request to it.

**A switched-off watch shows up.** Disable that device in Home Assistant.

**Home Assistant asks me to sign in again.** The token expired or was revoked. Enter your password again.

**A map shows an impossible speed or "no signal".** A watch position can be imprecise and jump. Wait for the next positions.

## Words used here

- **Integration:** an add-in that connects Home Assistant to a device or service.
- **Device tracker:** a Home Assistant entity that holds a location.
- **Token:** a temporary key used instead of your password.

## Licence

[MIT](LICENSE)
