import React, { useState } from "react";
import {
  Button,
  Dialog,
  Footer,
  Header,
  Input,
} from "./components/common";
import {
  changePassword,
  getCurrentUser,
  loginWithCredentials,
  logoutUser,
  registerAccount,
  updateProfile,
} from "./helpers";
import { UserPanel } from "./panels/user_panel";
import { WebAdminPanel } from "./panels/web_admin";

export default function App() {
  const [user, setUser] = useState(() => getCurrentUser());
  const [activePanel, setActivePanel] = useState("user_panel");
  const [authMode, setAuthMode] = useState("login");
  const [loginOpen, setLoginOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);

  // Auth form fields
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [firstName, setFirstName] = useState("");
  const [password, setPassword] = useState("");
  const [authError, setAuthError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  // Profile & password fields
  const [profileEmail, setProfileEmail] = useState("");
  const [profileFirstName, setProfileFirstName] = useState("");
  const [profileLastName, setProfileLastName] = useState("");
  const [oldPassword, setOldPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [profileMsg, setProfileMsg] = useState("");

  function openLoginDialog() {
    setAuthError("");
    setAuthMode("login");
    setLoginOpen(true);
  }

  function closeLoginDialog() {
    setAuthError("");
    setLoginOpen(false);
  }

  function openProfileDialog() {
    setProfileMsg("");
    setProfileEmail(user?.email || "");
    setProfileFirstName(user?.first_name || "");
    setProfileLastName(user?.last_name || "");
    setOldPassword("");
    setNewPassword("");
    setProfileOpen(true);
  }

  async function handleAuthSubmit(e) {
    e.preventDefault();
    setAuthError("");
    setSubmitting(true);
    try {
      if (authMode === "register") {
        await registerAccount({ username, email, firstName, password });
      }
      const loggedInUser = await loginWithCredentials({ username, password });
      setUser(loggedInUser);
      setLoginOpen(false);
      setUsername("");
      setEmail("");
      setFirstName("");
      setPassword("");
    } catch (err) {
      setAuthError(err.message || "Authentication failed");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleProfileSave(e) {
    e.preventDefault();
    setProfileMsg("");
    try {
      const updated = await updateProfile({
        email: profileEmail,
        first_name: profileFirstName,
        last_name: profileLastName,
      });
      setUser(updated);
      setProfileMsg("Profile updated successfully.");
    } catch (err) {
      setProfileMsg(err.message || "Failed to update profile.");
    }
  }

  async function handlePasswordSave(e) {
    e.preventDefault();
    setProfileMsg("");
    try {
      await changePassword({ old_password: oldPassword, new_password: newPassword });
      setOldPassword("");
      setNewPassword("");
      setProfileMsg("Password changed successfully.");
    } catch (err) {
      setProfileMsg(err.message || "Failed to change password.");
    }
  }

  function handleLogout() {
    logoutUser();
    setUser(null);
  }

  return (
    <div className="app-shell">
      <Header
        title="CompSciTrail — Computing Science Toolkit"
        user={user}
        onOpenLogin={openLoginDialog}
        onOpenProfile={openProfileDialog}
        onLogout={handleLogout}
      />

      <main className="app-main">
        <div style={{ display: "flex", gap: 8, marginBottom: 16, flexWrap: "wrap" }}>
          <Button
            variant={activePanel === "user_panel" ? "primary" : "secondary"}
            onClick={() => setActivePanel("user_panel")}
          >
            Learning Portal (User Panel)
          </Button>
          <Button
            variant={activePanel === "web_admin" ? "primary" : "secondary"}
            onClick={() => setActivePanel("web_admin")}
          >
            Admin Dashboard
          </Button>
        </div>

        {activePanel === "web_admin" ? (
          <WebAdminPanel user={user} onOpenLogin={openLoginDialog} />
        ) : (
          <UserPanel />
        )}
      </main>

      <Footer
        text={`CompSciTrail — Computing Science Toolkit (${
          activePanel === "web_admin" ? "Admin Dashboard" : "Learning Portal"
        })`}
      />

      <Dialog
        open={loginOpen}
        title={authMode === "register" ? "Create Student Account" : "Sign In to CompSciTrail"}
        onClose={closeLoginDialog}
      >
        <div style={{ display: "flex", gap: 8, marginBottom: 14 }}>
          <Button
            variant={authMode === "login" ? "primary" : "secondary"}
            onClick={() => {
              setAuthMode("login");
              setAuthError("");
            }}
          >
            Sign In
          </Button>
          <Button
            variant={authMode === "register" ? "primary" : "secondary"}
            onClick={() => {
              setAuthMode("register");
              setAuthError("");
            }}
          >
            Register
          </Button>
        </div>

        <form onSubmit={handleAuthSubmit}>
          <Input
            id="auth-username"
            label="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            placeholder="Enter username"
            required
          />
          {authMode === "register" && (
            <>
              <Input
                id="auth-email"
                label="Email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="student@example.com"
              />
              <Input
                id="auth-first-name"
                label="First Name"
                value={firstName}
                onChange={(e) => setFirstName(e.target.value)}
                placeholder="Your first name"
              />
            </>
          )}
          <Input
            id="auth-password"
            label="Password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Enter password"
            error={authError}
            required
          />
          <Button type="submit" disabled={submitting}>
            {submitting
              ? "Please wait..."
              : authMode === "register"
              ? "Create Account"
              : "Sign In"}
          </Button>
        </form>
      </Dialog>

      <Dialog
        open={profileOpen}
        title="Profile & Password Management"
        onClose={() => setProfileOpen(false)}
      >
        {profileMsg && <p style={{ fontWeight: 600 }}>{profileMsg}</p>}
        <form onSubmit={handleProfileSave} style={{ marginBottom: 18 }}>
          <Input
            id="profile-email"
            label="Email"
            type="email"
            value={profileEmail}
            onChange={(e) => setProfileEmail(e.target.value)}
          />
          <Input
            id="profile-first-name"
            label="First Name"
            value={profileFirstName}
            onChange={(e) => setProfileFirstName(e.target.value)}
          />
          <Input
            id="profile-last-name"
            label="Last Name"
            value={profileLastName}
            onChange={(e) => setProfileLastName(e.target.value)}
          />
          <Button type="submit">Update Profile</Button>
        </form>

        <form onSubmit={handlePasswordSave}>
          <Input
            id="old-password"
            label="Current Password"
            type="password"
            value={oldPassword}
            onChange={(e) => setOldPassword(e.target.value)}
            required
          />
          <Input
            id="new-password"
            label="New Password"
            type="password"
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
            required
          />
          <Button type="submit" variant="secondary">Change Password</Button>
        </form>
      </Dialog>
    </div>
  );
}
