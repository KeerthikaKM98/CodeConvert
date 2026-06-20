package com.example.mini;

/**
 * Minimal in-repo fixture type for the Java-sidecar CI smoke (Sprint 2.1, story R3).
 *
 * <p>Plain Java on purpose: no Spring, no records — so the zero-dependency spike resolves
 * project and JDK types without any classpath, independent of the running JDK's language
 * level. This file exists so CI can compile and exercise the sidecar hermetically; it is
 * not a benchmark service.
 */
public class Widget {

    private Long id;
    private String name;

    public Long getId() {
        return id;
    }

    public String getName() {
        return name;
    }
}
