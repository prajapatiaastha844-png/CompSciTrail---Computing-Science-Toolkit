import React from "react";

export default function Input({
  label,
  id,
  type = "text",
  value,
  onChange,
  placeholder = "",
  error = "",
  required = false,
  ...rest
}) {
  return (
    <div className="cst-field">
      {label && (
        <label className="cst-field__label" htmlFor={id}>
          {label}
        </label>
      )}
      <input
        id={id}
        type={type}
        value={value}
        onChange={onChange}
        placeholder={placeholder}
        required={required}
        className="cst-field__input"
        {...rest}
      />
      {error && <span className="cst-field__error">{error}</span>}
    </div>
  );
}
