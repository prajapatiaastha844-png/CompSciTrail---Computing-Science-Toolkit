import React from "react";

export default function Button({
  children,
  variant = "primary",
  type = "button",
  disabled = false,
  onClick,
  ...rest
}) {
  return (
    <button
      type={type}
      disabled={disabled}
      onClick={onClick}
      className={`cst-btn cst-btn--${variant}`}
      {...rest}
    >
      {children}
    </button>
  );
}
