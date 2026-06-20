package com.example.mini;

/**
 * Subtype so the spike can prove project-inheritance resolution to a fully-qualified name
 * with no classpath (the sidecar's core guarantee, mirrored hermetically in CI).
 */
public class NamedWidget extends Widget {

    private String label;

    public String getLabel() {
        return label;
    }
}
