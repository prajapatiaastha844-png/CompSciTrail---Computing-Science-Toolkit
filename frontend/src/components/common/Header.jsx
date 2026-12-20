import React from "react";
import Button from "./Button";

export default function Header({
  title = "CompSciTrail",
  user,
  onOpenLogin,
  onOpenProfile,
  onLogout,
}) {
  return (
    <header className="cst-header">
      <div className="cst-header__brand">{title}</div>
      <nav className="cst-header__nav">
        {user ? (
          <>
            <span>
              Signed in as <strong>{user.username}</strong>
            </span>
            {onOpenProfile && (
              <Button variant="secondary" onClick={onOpenProfile}>
                Profile
              </Button>
            )}
            <Button variant="secondary" onClick={onLogout}>
              Logout
            </Button>
          </>
        ) : (
          <Button variant="primary" onClick={onOpenLogin}>
            Sign In / Register
          </Button>
        )}
      </nav>
    </header>
  );
}
