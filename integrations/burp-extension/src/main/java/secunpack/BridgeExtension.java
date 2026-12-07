package secunpack;
import burp.api.montoya.BurpExtension;
import burp.api.montoya.MontoyaApi;
import javax.swing.*;
import java.net.URI;
import java.net.http.*;
import java.time.*;
import java.util.*;

public class BridgeExtension implements BurpExtension {
 private final JTextField address=new JTextField("http://127.0.0.1:8790",24), task=new JTextField("1",8);
 private final JPasswordField token=new JPasswordField(32);
 private final JCheckBox batch=new JCheckBox("Allow selected batch");
 private final JLabel status=new JLabel("Not paired");
 public static URI endpoint(String base,String route){
  URI u=URI.create(base);
  if(!"http".equals(u.getScheme())||!"127.0.0.1".equals(u.getHost())||u.getUserInfo()!=null||u.getQuery()!=null||u.getFragment()!=null||!(u.getPath().isEmpty()||u.getPath().equals("/")))throw new IllegalArgumentException("Loopback HTTP address required");
  return URI.create(base.replaceAll("/$","")+route);
 }
 static String quote(String s){return "\""+s.replace("\\","\\\\").replace("\"","\\\"").replace("\r","\\r").replace("\n","\\n").replace("\t","\\t")+"\"";}
 private void send(String route,String body){
  try{
   URI uri=endpoint(address.getText(),route);String key=new String(token.getPassword());
   HttpRequest request=HttpRequest.newBuilder(uri).timeout(Duration.ofSeconds(15)).header("Content-Type","application/json").header("Authorization","Bearer "+key).POST(HttpRequest.BodyPublishers.ofString(body)).build();
   status.setText("Sending...");
   HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(5)).followRedirects(HttpClient.Redirect.NEVER).build().sendAsync(request,HttpResponse.BodyHandlers.ofString()).whenComplete((r,e)->SwingUtilities.invokeLater(()->status.setText(e!=null?"Connection failed": "HTTP "+r.statusCode()+" "+r.body())));
  }catch(Exception e){status.setText("Invalid settings or request");}
 }
 public void initialize(MontoyaApi api){
  api.extension().setName("SecUnpack Bridge");
  JPanel panel=new JPanel();panel.setLayout(new BoxLayout(panel,BoxLayout.Y_AXIS));
  panel.add(new JLabel("Local service address"));panel.add(address);panel.add(new JLabel("Pairing token (confirm in workbench first)"));panel.add(token);panel.add(new JLabel("Default research task"));panel.add(task);panel.add(batch);
  JButton test=new JButton("Test connection"),clear=new JButton("Clear local pairing");panel.add(test);panel.add(clear);panel.add(status);
  test.addActionListener(e->send("/bridge/health","{}"));clear.addActionListener(e->{token.setText("");status.setText("Not paired; revoke token in workbench too");});
  api.userInterface().registerSuiteTab("SecUnpack Bridge",panel);
  api.userInterface().registerContextMenuItemsProvider(new burp.api.montoya.ui.contextmenu.ContextMenuItemsProvider(){
 public java.util.List<java.awt.Component> provideMenuItems(burp.api.montoya.ui.contextmenu.ContextMenuEvent event){
   var selected=new ArrayList<>(event.selectedRequestResponses());
   if(selected.isEmpty())event.messageEditorRequestResponse().ifPresent(e->selected.add(e.requestResponse()));
   if(selected.isEmpty())return List.of();
   JMenuItem menu=new JMenuItem("Send to SecUnpack");
   menu.addActionListener(e->{
    if(selected.size()>100||selected.size()>1&&!batch.isSelected()){status.setText("Enable batch explicitly; maximum 100 records");return;}
    try{
     int id=Integer.parseInt(task.getText());List<String> rows=new ArrayList<>();
     for(var rr:selected){String req=Base64.getEncoder().encodeToString(rr.request().toByteArray().getBytes());String res=rr.response()==null?"null":quote(Base64.getEncoder().encodeToString(rr.response().toByteArray().getBytes()));
      rows.add("{\"url\":"+quote(rr.request().url())+",\"method\":"+quote(rr.request().method())+",\"request\":"+quote(req)+",\"response\":"+res+",\"time\":"+quote(Instant.now().toString())+",\"source\":\"burp-selected-export\"}");}
     send("/bridge/records","{\"task\":"+id+",\"records\":["+String.join(",",rows)+"]}");
    }catch(Exception ex){status.setText("Cannot serialize selection or invalid task");}
   });return List.of(menu);
  }});
 }
}
