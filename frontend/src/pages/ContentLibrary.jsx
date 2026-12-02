import { useEffect, useState } from "react";
import {
  getContentLibrary,
  getContentItem,
  updateContentItem,
} from "../services/api";
import "./ContentLibrary.css";

function ContentLibrary() {
  const [content, setContent] = useState([]);
  const [search, setSearch] = useState("");
  const [platform, setPlatform] = useState("");
  const [reviewStatus, setReviewStatus] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedContent, setSelectedContent] = useState(null);
  const [modalMode, setModalMode] = useState("");
  const [detailLoading, setDetailLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [actionError, setActionError] = useState("");

  const [editForm, setEditForm] = useState({
    Topic: "",
    Caption: "",
    Content_Body: "",
    Hashtags: "",
    Call_To_Action: "",
  });

  async function loadContent(filters = {}) {
    try {
      setLoading(true);
      setError("");

      const response = await getContentLibrary(filters);

      setContent(response.data || []);
    } catch (err) {
      setError(
        err.message || "Unable to load content library."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadContent();
  }, []);

  function handleSearch(event) {
    event.preventDefault();

    loadContent({
      search,
      platform,
      review_status: reviewStatus,
    });
  }

  function clearFilters() {
    setSearch("");
    setPlatform("");
    setReviewStatus("");
    loadContent();
  }

  function getStatusClass(status) {
    return String(status || "Unknown")
      .toLowerCase()
      .replaceAll(" ", "-");
  }

    async function openContent(contentId, mode) {
    try {
      setDetailLoading(true);
      setActionError("");
      setSelectedContent(null);
      setModalMode(mode);

      const response = await getContentItem(contentId);
      const item = response.data;

      setSelectedContent(item);

      if (mode === "edit") {
        setEditForm({
          Topic: item.Topic || "",
          Caption: item.Caption || "",
          Content_Body: item.Content_Body || "",
          Hashtags: item.Hashtags || "",
          Call_To_Action: item.Call_To_Action || "",
        });
      }
    } catch (err) {
      setActionError(
        err.message || "Unable to retrieve content."
      );
    } finally {
      setDetailLoading(false);
    }
  }

  function closeModal() {
    setSelectedContent(null);
    setModalMode("");
    setActionError("");
  }

  async function handleUpdate(event) {
    event.preventDefault();

    try {
      setSaving(true);
      setActionError("");

      const response = await updateContentItem(
        selectedContent.Content_ID,
        editForm
      );

      setSelectedContent(response.data);
      setModalMode("view");

      await loadContent({
        search,
        platform,
        review_status: reviewStatus,
      });
    } catch (err) {
      setActionError(
        err.message || "Unable to update content."
      );
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="content-library-page">
      <div className="page-header">
        <div>
          <h1>Content Library</h1>
          <p>
            Manage, search and organize your AI-generated content.
          </p>
        </div>

        <button
          className="refresh-button"
          onClick={() =>
            loadContent({
              search,
              platform,
              review_status: reviewStatus,
            })
          }
        >
          Refresh
        </button>
      </div>

      <div className="library-stats">
        <div className="library-stat-card">
          <span>Total Content</span>
          <h2>{content.length}</h2>
        </div>
      </div>

      <form className="library-filters" onSubmit={handleSearch}>
        <input
          type="text"
          placeholder="Search topics, captions, hashtags..."
          value={search}
          onChange={(event) => setSearch(event.target.value)}
        />

        <select
          value={platform}
          onChange={(event) => setPlatform(event.target.value)}
        >
          <option value="">All Platforms</option>
          <option value="Instagram">Instagram</option>
          <option value="Facebook">Facebook</option>
          <option value="LinkedIn">LinkedIn</option>
        </select>

        <select
          value={reviewStatus}
          onChange={(event) =>
            setReviewStatus(event.target.value)
          }
        >
          <option value="">All Review Statuses</option>
          <option value="Pending">Pending</option>
          <option value="Approved">Approved</option>
          <option value="Rejected">Rejected</option>
          <option value="Changes Requested">Changes Requested</option>
        </select>

        <button type="submit">Search</button>

        <button
          type="button"
          className="clear-filter-button"
          onClick={clearFilters}
        >
          Clear
        </button>
      </form>

      {error && (
        <div className="library-error">
          {error}
          <button onClick={() => loadContent()}>
            Try Again
          </button>
        </div>
      )}

      {loading ? (
        <div className="library-message">
          Loading content library...
        </div>
      ) : !error && content.length === 0 ? (
        <div className="library-empty">
          <h3>No content found</h3>
          <p>
            Generated content will appear here when available.
          </p>
        </div>
      ) : !error ? (
        <div className="library-table-container">
          <table className="library-table">
            <thead>
              <tr>
                <th>Topic</th>
                <th>Platform</th>
                <th>Content Preview</th>
                <th>Review Status</th>
                <th>Generated At</th>
              </tr>
            </thead>

            <tbody>
              {content.map((item) => (
                <tr key={item.Content_ID}>
                  <td>
                    <strong>{item.Topic || "Untitled"}</strong>
                    <small>{item.Content_ID}</small>
                  </td>

                  <td>{item.Platform || "—"}</td>

                  <td>
                    <div className="content-preview">
                      {item.Caption ||
                        item.Content_Body ||
                        "No content available"}
                    </div>
                  </td>

                  <td>
                    <span
                      className={`review-badge ${getStatusClass(
                        item.Review_Status
                      )}`}
                    >
                      {item.Review_Status || "Unknown"}
                    </span>
                  </td>

                  <td>
                    {item.Generated_At
                      ? String(item.Generated_At).slice(0, 10)
                      : "—"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
    </div>
  );
}

export default ContentLibrary;
