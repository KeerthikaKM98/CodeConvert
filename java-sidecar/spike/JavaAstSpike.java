package dev.codeconvertion.javaast;

import com.sun.source.tree.ClassTree;
import com.sun.source.tree.CompilationUnitTree;
import com.sun.source.tree.Tree;
import com.sun.source.util.JavacTask;
import com.sun.source.util.TreePath;
import com.sun.source.util.Trees;

import javax.lang.model.element.AnnotationMirror;
import javax.lang.model.element.Element;
import javax.lang.model.element.ElementKind;
import javax.lang.model.element.ExecutableElement;
import javax.lang.model.element.PackageElement;
import javax.lang.model.element.TypeElement;
import javax.lang.model.element.TypeParameterElement;
import javax.lang.model.element.VariableElement;
import javax.lang.model.type.TypeKind;
import javax.lang.model.type.TypeMirror;
import javax.tools.Diagnostic;
import javax.tools.DiagnosticCollector;
import javax.tools.JavaCompiler;
import javax.tools.JavaFileObject;
import javax.tools.StandardJavaFileManager;
import javax.tools.ToolProvider;

import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.stream.Collectors;
import java.util.stream.Stream;

/**
 * Wave-0 SPIKE (ADR-0006): proves the Java-parsing sidecar contract. A Java process
 * resolves types with the JDK compiler/Tree API (zero external deps) and emits a
 * versioned JSON "java_ast" envelope for the Python orchestrator. Production (story 3.1)
 * swaps the resolver for JavaParser + SymbolSolver behind the same schema.
 * Usage: JavaAstSpike <source-root> [output.json]
 */
public final class JavaAstSpike {

    private static final String ENVELOPE_VERSION = "0.1.0";
    private static final int MAX_DIAGNOSTICS = 40;

    public static void main(String[] args) throws IOException {
        if (args.length < 1) {
            System.err.println("usage: JavaAstSpike <source-root> [output.json]");
            System.exit(2);
            return;
        }
        Path root = Paths.get(args[0]).toAbsolutePath().normalize();

        List<File> javaFiles;
        try (Stream<Path> walk = Files.walk(root)) {
            javaFiles = walk.filter(p -> p.toString().endsWith(".java"))
                    .filter(p -> p.toString().replace((char) 92, '/').contains("/src/main/java/"))
                    .sorted()
                    .map(Path::toFile)
                    .collect(Collectors.toList());
        }

        JavaCompiler compiler = ToolProvider.getSystemJavaCompiler();
        if (compiler == null) {
            System.err.println("No system Java compiler (need a JDK, not a JRE).");
            System.exit(3);
            return;
        }

        DiagnosticCollector<JavaFileObject> diags = new DiagnosticCollector<>();
        StandardJavaFileManager fm =
                compiler.getStandardFileManager(diags, Locale.ROOT, StandardCharsets.UTF_8);
        Iterable<? extends JavaFileObject> units = fm.getJavaFileObjectsFromFiles(javaFiles);

        // No framework classpath, on purpose: project + JDK types resolve; Spring/Jakarta
        // types surface as ERROR types and land in diagnostics, confirming the "needs
        // dependency jars" risk the production sidecar resolves.
        List<String> options = List.of("-proc:none");
        JavacTask task = (JavacTask) compiler.getTask(null, fm, diags, options, null, units);

        List<TypeElement> topLevel = new ArrayList<>();
        try {
            Iterable<? extends CompilationUnitTree> parsed = task.parse();
            task.analyze();
            Trees trees = Trees.instance(task);
            for (CompilationUnitTree cu : parsed) {
                TreePath cuPath = new TreePath(cu);
                for (Tree decl : cu.getTypeDecls()) {
                    if (decl instanceof ClassTree) {
                        Element el = trees.getElement(new TreePath(cuPath, decl));
                        if (el instanceof TypeElement) {
                            topLevel.add((TypeElement) el);
                        }
                    }
                }
            }
        } catch (IOException ioe) {
            System.err.println("parse/analyze failed: " + ioe.getMessage());
        }
        topLevel.sort((a, b) ->
                a.getQualifiedName().toString().compareTo(b.getQualifiedName().toString()));

        List<Object> types = new ArrayList<>();
        for (TypeElement te : topLevel) {
            types.add(describeType(te));
        }

        int errorCount = 0;
        List<Object> diagList = new ArrayList<>();
        for (Diagnostic<? extends JavaFileObject> d : diags.getDiagnostics()) {
            if (d.getKind() == Diagnostic.Kind.ERROR) {
                errorCount++;
            }
            if (diagList.size() < MAX_DIAGNOSTICS) {
                Map<String, Object> dm = new LinkedHashMap<>();
                dm.put("severity", d.getKind().toString().toLowerCase(Locale.ROOT));
                dm.put("code", d.getCode());
                dm.put("message", firstLine(d.getMessage(Locale.ROOT)));
                dm.put("file", d.getSource() == null ? null : new File(d.getSource().getName()).getName());
                dm.put("line", d.getLineNumber());
                diagList.add(dm);
            }
        }

        Map<String, Object> source = new LinkedHashMap<>();
        source.put("root", root.toString());
        source.put("files_parsed", javaFiles.size());

        Map<String, Object> resolution = new LinkedHashMap<>();
        resolution.put("types", topLevel.size());
        resolution.put("diagnostic_errors", errorCount);

        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("java_ast_version", ENVELOPE_VERSION);
        envelope.put("generated_by",
                "java-sidecar-spike (JDK " + System.getProperty("java.version") + " compiler API)");
        envelope.put("source", source);
        envelope.put("resolution_summary", resolution);
        envelope.put("types", types);
        envelope.put("diagnostics", diagList);

        String json = Json.write(envelope);
        if (args.length >= 2) {
            Files.write(Paths.get(args[1]), json.getBytes(StandardCharsets.UTF_8));
            System.err.println("wrote " + args[1] + " (" + topLevel.size()
                    + " types, " + errorCount + " resolution errors)");
        } else {
            System.out.print(json);
        }
    }

    private static Map<String, Object> describeType(TypeElement te) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("qualified_name", te.getQualifiedName().toString());
        m.put("simple_name", te.getSimpleName().toString());
        m.put("package", packageOf(te));
        m.put("kind", normalizeKind(te.getKind()));
        m.put("modifiers", modifiers(te));

        TypeMirror sup = te.getSuperclass();
        boolean supResolved = sup.getKind() != TypeKind.ERROR && sup.getKind() != TypeKind.NONE;
        m.put("superclass", sup.getKind() == TypeKind.NONE ? null : sup.toString());
        m.put("superclass_resolved", supResolved);

        List<Object> ifaces = new ArrayList<>();
        for (TypeMirror i : te.getInterfaces()) {
            Map<String, Object> im = new LinkedHashMap<>();
            im.put("type", i.toString());
            im.put("resolved", i.getKind() != TypeKind.ERROR);
            ifaces.add(im);
        }
        m.put("interfaces", ifaces);

        List<Object> tparams = new ArrayList<>();
        for (TypeParameterElement tp : te.getTypeParameters()) {
            tparams.add(tp.getSimpleName().toString());
        }
        m.put("type_parameters", tparams);
        m.put("annotations", annotationsOf(te));

        List<Object> fields = new ArrayList<>();
        List<Object> enumConstants = new ArrayList<>();
        List<Object> methods = new ArrayList<>();
        for (Element e : te.getEnclosedElements()) {
            switch (e.getKind()) {
                case FIELD:
                    fields.add(describeField((VariableElement) e));
                    break;
                case ENUM_CONSTANT:
                    enumConstants.add(e.getSimpleName().toString());
                    break;
                case METHOD:
                case CONSTRUCTOR:
                    methods.add(describeMethod((ExecutableElement) e));
                    break;
                default:
                    break;
            }
        }
        m.put("fields", fields);
        if (!enumConstants.isEmpty()) {
            m.put("enum_constants", enumConstants);
        }
        m.put("methods", methods);
        return m;
    }

    private static Map<String, Object> describeField(VariableElement f) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("name", f.getSimpleName().toString());
        TypeMirror t = f.asType();
        m.put("type", t.toString());
        m.put("type_resolved", t.getKind() != TypeKind.ERROR);
        m.put("modifiers", modifiers(f));
        m.put("annotations", annotationsOf(f));
        return m;
    }

    private static Map<String, Object> describeMethod(ExecutableElement me) {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("name", me.getSimpleName().toString());
        TypeMirror rt = me.getReturnType();
        m.put("return_type", rt.toString());
        m.put("return_type_resolved", rt.getKind() != TypeKind.ERROR);

        List<Object> params = new ArrayList<>();
        for (VariableElement p : me.getParameters()) {
            Map<String, Object> pm = new LinkedHashMap<>();
            pm.put("name", p.getSimpleName().toString());
            TypeMirror pt = p.asType();
            pm.put("type", pt.toString());
            pm.put("type_resolved", pt.getKind() != TypeKind.ERROR);
            params.add(pm);
        }
        m.put("parameters", params);

        List<Object> throwsList = new ArrayList<>();
        for (TypeMirror tt : me.getThrownTypes()) {
            throwsList.add(tt.toString());
        }
        m.put("throws", throwsList);
        m.put("modifiers", modifiers(me));
        m.put("annotations", annotationsOf(me));
        return m;
    }

    private static List<Object> annotationsOf(Element e) {
        List<Object> out = new ArrayList<>();
        for (AnnotationMirror am : e.getAnnotationMirrors()) {
            Map<String, Object> a = new LinkedHashMap<>();
            TypeMirror at = am.getAnnotationType();
            a.put("name", at.toString());
            a.put("resolved", at.getKind() != TypeKind.ERROR);
            out.add(a);
        }
        return out;
    }

    private static List<Object> modifiers(Element e) {
        List<Object> out = new ArrayList<>();
        for (javax.lang.model.element.Modifier mod : e.getModifiers()) {
            out.add(mod.toString().toLowerCase(Locale.ROOT));
        }
        return out;
    }

    private static String normalizeKind(ElementKind k) {
        return k == ElementKind.ANNOTATION_TYPE ? "annotation" : k.toString().toLowerCase(Locale.ROOT);
    }

    private static String packageOf(TypeElement te) {
        Element e = te.getEnclosingElement();
        while (e != null && e.getKind() != ElementKind.PACKAGE) {
            e = e.getEnclosingElement();
        }
        return e == null ? "" : ((PackageElement) e).getQualifiedName().toString();
    }

    private static String firstLine(String s) {
        if (s == null) {
            return null;
        }
        int nl = s.indexOf((char) 10);
        return nl < 0 ? s : s.substring(0, nl);
    }

    /** Compact dependency-free JSON writer; no quote/backslash source literals (uses char codes). */
    static final class Json {
        private static final char Q = (char) 34;
        private static final char BS = (char) 92;

        private Json() {
        }

        static String write(Object o) {
            StringBuilder sb = new StringBuilder();
            val(sb, o);
            sb.append((char) 10);
            return sb.toString();
        }

        @SuppressWarnings("unchecked")
        private static void val(StringBuilder sb, Object o) {
            if (o == null) {
                sb.append("null");
            } else if (o instanceof String) {
                str(sb, (String) o);
            } else if (o instanceof Boolean || o instanceof Number) {
                sb.append(o.toString());
            } else if (o instanceof Map) {
                Map<String, Object> m = (Map<String, Object>) o;
                sb.append('{');
                int i = 0;
                for (Map.Entry<String, Object> e : m.entrySet()) {
                    if (i++ > 0) {
                        sb.append(',');
                    }
                    str(sb, e.getKey());
                    sb.append(':');
                    val(sb, e.getValue());
                }
                sb.append('}');
            } else if (o instanceof List) {
                List<Object> l = (List<Object>) o;
                sb.append('[');
                for (int i = 0; i < l.size(); i++) {
                    if (i > 0) {
                        sb.append(',');
                    }
                    val(sb, l.get(i));
                }
                sb.append(']');
            } else {
                str(sb, o.toString());
            }
        }

        private static void str(StringBuilder sb, String s) {
            sb.append(Q);
            for (int i = 0; i < s.length(); i++) {
                char c = s.charAt(i);
                if (c == Q || c == BS) {
                    sb.append(BS).append(c);
                } else if (c == (char) 10) {
                    sb.append(BS).append('n');
                } else if (c == (char) 13) {
                    sb.append(BS).append('r');
                } else if (c == (char) 9) {
                    sb.append(BS).append('t');
                } else if (c < 0x20) {
                    sb.append(BS).append('u');
                    String h = Integer.toHexString(c);
                    for (int z = h.length(); z < 4; z++) {
                        sb.append('0');
                    }
                    sb.append(h);
                } else {
                    sb.append(c);
                }
            }
            sb.append(Q);
        }
    }
}
