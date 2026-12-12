# Undang XYZ Overview & Tutorial

**Undang XYZ** ([undang.xyz](https://undang.xyz)) is an instant digital invitation platform built to make creating, customizing, and distributing online invitations fast and accessible — designed so users can launch an invitation in under 5 minutes.

Running in production since **December 13, 2025** (~1 year), it brings together a guided invitation wizard, a **WYSIWYG live visual editor**, **payment gateway integration** for instant activation, and an end-to-end **guest management** dashboard.

---

## Core Capabilities

| Capability | Summary |
| --- | --- |
| **WYSIWYG Invitation Editor** | Edit invitation covers, stories, text, and gallery images directly in place — what you see is what you get. |
| **Payment Gateway Integration** | Supports automated instant activation via Virtual Account and E-Wallet, as well as manual bank transfer with receipt upload. |
| **6-Step Invitation Wizard** | Guided flow covering package selection, theme preview, custom URL slug check, optional add-ons, order review, and payment. |
| **Guest & Access Management** | Add guests manually or via bulk import, assign categories (VIP, Family, Friends), and control Public vs. Private access with per-guest Access Tokens. |
| **WhatsApp Broadcast Templates** | Customizable message templates with dynamic variables (`{name}`, `{link}`, `{code}`) and live preview before sharing. |
| **Real-Time RSVP & Wishes** | Monitor guest attendance confirmations (`YA` / `MUNGKIN`) and reply to guest wishes directly from the dashboard. |
| **QR Code Check-In** | Built-in browser camera QR scanner to record guest arrival at the venue accurately. |

### End-to-End Flow

```mermaid
flowchart LR
    A[Account Setup / Google OAuth] --> B[6-Step Invitation Wizard]
    B --> C[Payment Gateway / Manual Transfer]
    C -->|Status: Aktif| D[WYSIWYG Editor & Event Settings]
    D --> E[Guest List & WhatsApp Templates]
    E --> F[Real-Time RSVP & QR Check-In]
```

---

## 1. Account Management

### Register an Account

Registering on **Undang XYZ** does not require entering a password upfront:

* **Register with Email**
  1. Open the registration page.
  2. Enter your full name (optional) and email address.
  3. Click **"Send Setup Link"**.
  4. Open the secure link sent to your email to set your password and activate the account.
* **Register with Google**
  * Click **"Continue with Google"** to sign up or log in instantly using a Google account.

### Forgot Password

1. Open the Login page and click **"Lupa Kata Sandi?"** below the login form.
2. Enter your registered email address and click **"Kirim Instruksi"**.
3. Check your inbox (and Spam/Promotions folders if needed) for the reset link.
4. Click the link, set a new password, and log back into the dashboard.

> **Security note:** Never share password reset links or verification codes. The Undang XYZ team will never ask for your password via SMS or phone.

---

## 2. Invitation Lifecycle

### Create an Invitation (6-Step Wizard)

Make sure you are signed in before starting the invitation wizard:

1. **Choose Package (`Pilih Paket`)** — Compare guest limits, active duration, and features from Economical to Premium tiers, then click **"Pilih Paket"**.
2. **Choose Theme (`Pilih Tema`)** — Filter themes by style (Modern, Traditional, Minimalist, etc.), open live previews, and click **"Gunakan Tema"**.
3. **Customize URL & Details (`Sesuaikan URL`)** — Pick a unique slug (e.g. `budi-ani`) with automatic availability checking, and fill in the invitation title and event type.
4. **Add-ons (`Tambah Fitur Ekstra`)** — Optionally attach extra features such as advanced RSVP, Digital Guestbook, or custom map integration.
5. **Review Order (`Review & Konfirmasi`)** — Verify the package, URL, and total cost, then click **"Lanjutkan ke Pembayaran"**.
6. **Complete Payment (`Selesaikan Pembayaran`)** — Choose between:
   * **Automated Payment Gateway**: Virtual Account or E-Wallet for instant activation without manual confirmation.
   * **Manual Bank Transfer**: Upload proof of payment in the **Payments** menu for admin verification.

Once payment is verified, the invitation status switches to **Aktif**, unlocking full event customization and guest management.

### Edit an Invitation (WYSIWYG Editor)

1. Open the **"Undangan Saya"** menu and click the edit icon on the target invitation card.
2. **Edit directly with WYSIWYG**:
   * **Edit Cover**: Update cover photos, headings, and couple/event info directly on the page.
   * **Edit Content**: Modify stories, captions, and text blocks in place.
   * **Replace Images**: Click any image directly to swap it from your gallery.
3. **Configure Advanced Settings**:
   * **Time & Location**: Set event schedules, venues, and map details.
   * **Gift Love**: Add one or more bank accounts or digital wallets.
   * **Visibility**: Toggle between **Public** and **Private** access.
4. **Save Changes**: Click Save. Note how visibility depends on publication status:
   * **Published**: Changes appear immediately to guests visiting the invitation link.
   * **Draft**: Changes remain visible only to you until switched back to Published.

### Delete an Invitation

1. Open **"Undangan Saya"** from the sidebar.
2. Click the trash icon on the invitation card.
   * If the status is still **Published**, switch it to **Draft** first — only Draft invitations can be deleted.
3. Click **"Hapus Permanen"** on the confirmation prompt.

> **Warning:** Deleting an invitation permanently removes all associated guest lists and guestbook entries and cannot be undone.

---

## 3. Guest Management, WhatsApp Templates, RSVP & QR Check-In

### Add Guests & Access Modes

Open **Manajemen Tamu** from the dashboard:

* **Registered Guests**: Click **"+ Tambah Tamu"** to add guests individually or via bulk import. Fill in Full Name, WhatsApp number (e.g. `62812...`), and Category (`VIP`, `Teman`, `Keluarga`), then click **"Buat Entri Tamu"**.
* **Access Token (Private Invitations)**: The system automatically generates a numeric access code under each guest's name, used as a passcode when the invitation is set to **Private**.
* **Public Link (Public Invitations)**: For **Public** invitations, you can share personalized links directly without pre-registering every guest:

```text
https://undang.xyz/i/nama-undangan?to=NamaTamu
```

### Customize WhatsApp Message Templates

1. In **Manajemen Tamu**, click **"Template WhatsApp"**.
2. Compose your message in the **Edit** tab using built-in dynamic variables:
   * `{name}` — Replaced automatically with the guest's name.
   * `{link}` — Replaced automatically with that guest's invitation URL.
   * `{code}` — Replaced automatically with that guest's Access Token.
3. Switch to the **Pratinjau** (Preview) tab to verify formatting with sample data, then click **"Simpan"** (or **"Reset"** to restore the default template).
4. Click the WhatsApp icon on any guest row to send the personalized message directly.

### Monitor RSVP & Reply to Wishes

* **Via Notifications**: Click the bell icon at the bottom of your account screen to view recent RSVP updates or wishes.
* **Via Guest Manager**: Open **Manajemen Tamu** → select the invitation → **"Kelola Akses"**.
* **RSVP Statuses**:
  * **`YA`**: Guest confirmed attendance (*Akan Hadir*).
  * **`MUNGKIN`**: Guest is still uncertain (*Belum Ada Kepastian*).
* **Reply to Wishes**: Type a response in the guest comment thread and click **"Kirim Balasan"**.

### Guest Check-In via QR Code Scan

1. Go to **Manajemen Tamu** → select the invitation → **"Kelola Akses"** → **"Scan Tamu"**.
2. Grant browser camera access (**"Allow while visiting the site"** / **"Selalu Izinkan"**).
   * If you see *"Kamera tidak tersedia"*, open browser **Settings → Site settings → Camera**, find `undang.xyz` under **Not Allowed**, remove the block, and refresh the page.
3. Point the phone camera at the QR code on the guest's digital invitation (typically at the bottom-right corner).
4. Attendance status updates automatically on a successful scan; click **"Scan Tamu Berikutnya"** to continue checking in guests.

---

## Resources

* Live Platform: [undang.xyz](https://undang.xyz)
* Official Knowledge Base: [docs.undang.xyz](https://docs.undang.xyz)
* Related Blog Post: [Undang XYZ](/blog/undang-xyz)
