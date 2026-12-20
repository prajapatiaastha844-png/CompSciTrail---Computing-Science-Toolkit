import React, { useEffect, useState } from "react";
import { Button, Dialog, Input, Table } from "../../components/common";
import { apiRequest } from "../../helpers";

export default function UserPanel() {
  const [overview, setOverview] = useState(null);
  const [categories, setCategories] = useState([]);
  const [resources, setResources] = useState([]);
  const [tracks, setTracks] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState("");
  const [selectedTag, setSelectedTag] = useState("");
  const [searchQuery, setSearchQuery] = useState("");
  const [activeResource, setActiveResource] = useState(null);
  const [statusText, setStatusText] = useState("Loading learning platform...");

  useEffect(() => {
    let active = true;
    async function loadInitial() {
      try {
        const [publicRes, catRes, trackRes] = await Promise.all([
          apiRequest("/public/overview/"),
          apiRequest("/curriculum/categories/"),
          apiRequest("/curriculum/tracks/"),
        ]);
        if (!active) return;
        setOverview(publicRes.data);
        setCategories(catRes.results || []);
        setTracks(trackRes.results || []);
        setStatusText("Explore structured Computer Science tutorials and AI-tagged resources.");
      } catch {
        if (!active) return;
        setStatusText("API offline — start the Django backend to load live learning resources.");
      }
    }
    loadInitial();
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    let active = true;
    async function loadResources() {
      const params = new URLSearchParams();
      if (selectedCategory) params.set("category", selectedCategory);
      if (selectedTag) params.set("tag", selectedTag);
      if (searchQuery.trim()) params.set("search", searchQuery.trim());
      const qs = params.toString();
      try {
        const res = await apiRequest(`/curriculum/resources/${qs ? `?${qs}` : ""}`);
        if (!active) return;
        setResources(res.results || []);
      } catch {
        if (!active) return;
        setResources([]);
      }
    }
    loadResources();
    return () => {
      active = false;
    };
  }, [selectedCategory, selectedTag, searchQuery]);

  const resourceColumns = [
    { key: "title", label: "Resource Title" },
    { key: "category_name", label: "Category" },
    { key: "difficulty", label: "Level" },
    {
      key: "tags",
      label: "AI Tags",
      render: (row) => (
        <div style={{ display: "flex", flexWrap: "wrap", gap: 4 }}>
          {(row.tags || []).map((tag) => (
            <button
              key={tag}
              type="button"
              className="cst-tag"
              onClick={() => setSelectedTag(tag)}
              title={`Filter by #${tag}`}
            >
              #{tag}
            </button>
          ))}
        </div>
      ),
    },
    {
      key: "actions",
      label: "Read",
      render: (row) => (
        <Button variant="secondary" onClick={() => setActiveResource(row)}>
          Open
        </Button>
      ),
    },
  ];

  const trackColumns = [
    { key: "order", label: "#" },
    { key: "title", label: "Track" },
    { key: "description", label: "Description" },
  ];

  return (
    <>
      <section className="cst-card">
        <h1>Learn Computer Science Step by Step</h1>
        <p>{statusText}</p>
        {overview?.announcements?.length > 0 && (
          <ul>
            {overview.announcements.map((item) => (
              <li key={item.id}>
                <strong>{item.title}:</strong> {item.summary}
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="cst-card">
        <h2>Browse by Category</h2>
        <div className="cst-pill-row">
          <Button
            variant={selectedCategory === "" ? "primary" : "secondary"}
            onClick={() => setSelectedCategory("")}
          >
            All Categories
          </Button>
          {categories.map((cat) => (
            <Button
              key={cat.id}
              variant={selectedCategory === cat.slug ? "primary" : "secondary"}
              onClick={() => setSelectedCategory(cat.slug)}
            >
              {cat.name} ({cat.resource_count})
            </Button>
          ))}
        </div>

        <Input
          id="resource-search"
          label="Search Tutorials & Study Materials"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          placeholder="Search by keyword (e.g. Django, Binary Search, SQL, JWT)..."
        />

        {selectedTag && (
          <div style={{ marginBottom: 12, display: "flex", alignItems: "center", gap: 8 }}>
            <span>Active AI Tag filter: <strong>#{selectedTag}</strong></span>
            <Button variant="secondary" onClick={() => setSelectedTag("")}>
              Clear Tag
            </Button>
          </div>
        )}

        <Table
          columns={resourceColumns}
          data={resources}
          emptyMessage="No matching learning resources found."
        />
      </section>

      <section>
        <h2>Curriculum Tracks</h2>
        <Table
          columns={trackColumns}
          data={tracks}
          emptyMessage="No curriculum tracks yet."
        />
      </section>

      <Dialog
        open={Boolean(activeResource)}
        title={activeResource?.title || "Learning Resource"}
        onClose={() => setActiveResource(null)}
      >
        {activeResource && (
          <div>
            <p style={{ color: "var(--muted)", marginTop: 0 }}>
              {activeResource.category_name} · {activeResource.difficulty} · {activeResource.resource_type}
            </p>
            <p><strong>Summary:</strong> {activeResource.summary}</p>
            <p>{activeResource.content}</p>
            <div className="cst-pill-row">
              {(activeResource.tags || []).map((tag) => (
                <span key={tag} className="cst-tag">#{tag}</span>
              ))}
            </div>
          </div>
        )}
      </Dialog>
    </>
  );
}
