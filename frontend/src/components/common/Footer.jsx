import React from "react";

export default function Footer({ text = "CompSciTrail — Computing Science Toolkit (User Panel)" }) {
  return (
    <footer className="cst-footer">
      <span>{text}</span>
    </footer>
  );
}
