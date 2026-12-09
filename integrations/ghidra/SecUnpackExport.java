// Offline export; no sample execution. Run as a Ghidra postScript.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.program.model.listing.Function;
import com.google.gson.*;
import java.nio.file.*;
import java.time.Instant;
public class SecUnpackExport extends GhidraScript {
 public void run() throws Exception {
  String[] args=getScriptArgs();if(args.length!=1)throw new IllegalArgumentException("Output path required");
  JsonObject root=new JsonObject();root.addProperty("summary","Ghidra offline analysis; not a vulnerability verdict");root.addProperty("source_time",Instant.now().toString());
  JsonArray functions=new JsonArray(), strings=new JsonArray();DecompInterface decompiler=new DecompInterface();
  try {
   decompiler.openProgram(currentProgram);int count=0;
   for(Function f:currentProgram.getFunctionManager().getFunctions(true)){
    if(monitor.isCancelled()||count++>=500)break;
    JsonObject entry=new JsonObject();entry.addProperty("name",f.getName());entry.addProperty("address",f.getEntryPoint().toString());
    var result=decompiler.decompileFunction(f,5,monitor);
    if(result.decompileCompleted())entry.addProperty("decompiled",result.getDecompiledFunction().getC());
    else entry.addProperty("error",result.getErrorMessage());functions.add(entry);
   }
   var data=currentProgram.getListing().getDefinedData(true);int n=0;
   while(data.hasNext()&&n<2000){var item=data.next();Object value=item.getValue();if(value instanceof String){JsonObject entry=new JsonObject();entry.addProperty("address",item.getAddress().toString());entry.addProperty("text",value.toString());strings.add(entry);n++;}}
  }finally{decompiler.dispose();}
  root.add("functions",functions);root.add("strings",strings);
  Files.writeString(Path.of(args[0]),new GsonBuilder().setPrettyPrinting().create().toJson(root));
 }
}
