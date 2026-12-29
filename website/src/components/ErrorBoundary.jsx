import { Component } from "react";

// If a page crashes, show what happened instead of a blank screen.
export default class ErrorBoundary extends Component {
  state = { error: null };
  static getDerivedStateFromError(error) { return { error }; }
  componentDidCatch(error, info) { console.error("Page crashed:", error, info.componentStack); }
  render() {
    if (!this.state.error) return this.props.children;
    return (
      <div className="panel" role="alert">
        <h1>Something broke on this page</h1>
        <p className="state error">{String(this.state.error.message || this.state.error)}</p>
        <button className="button" onClick={() => { this.setState({ error: null }); window.location.reload(); }}>Reload</button>
      </div>
    );
  }
}
