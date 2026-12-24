package org.voxterrae.optimus.phone.lab;
import android.content.Context;
import java.io.File;
enum ModelProfile {
 INSTRUCT(0,"Instruct 2507 · respuesta directa","85e4a5b7b8ef0e48af0e8658f5aaab9c2324c76c1641493f4d1e25fce54b18b9","qwen3-4b-instruct-2507-q4-k-m-"),
 THINKING(1,"Thinking 2507 · razonamiento (64 tokens)","3e4cb14174460404e7a233e531675303b2fbf7749c02f91864fe311ab6344e4f","qwen3-4b-q4-k-m-");
 static final long SIZE=2497280480L;
 final int nativeKind;final String label,sha,prefix;
 ModelProfile(int nativeKind,String label,String sha,String prefix){this.nativeKind=nativeKind;this.label=label;this.sha=sha;this.prefix=prefix;}
 File file(Context c){return new File(c.getFilesDir(),prefix+sha+".gguf");}
 boolean present(Context c){File f=file(c);return f.isFile()&&f.length()==SIZE;}
 static ModelProfile fromDigest(String digest){for(ModelProfile p:values())if(p.sha.equals(digest))return p;return null;}
}
