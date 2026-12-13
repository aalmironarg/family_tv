package ar.familytv.panel;
import android.app.Activity;
import android.os.Bundle;
import android.content.Intent;
import android.widget.Toast;

public final class Acceso extends Activity {
    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        String[] rutas={"Netflix","Disney","Spotify","YouTube","Music","Retos","Lecturas"};
        String base="ar.familytv.piloto";
        for (String ruta:rutas) {
            if (!getPackageName().equals("ar.familytv.panel."+ruta.toLowerCase(java.util.Locale.ROOT))) continue;
            Intent entrada=new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LEANBACK_LAUNCHER)
                .setClassName(base,base+".Panel"+ruta)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
            try {startActivity(entrada);} catch (android.content.ActivityNotFoundException ex) {
                Toast.makeText(this,"Instalá Family TV 0.5 o posterior",Toast.LENGTH_LONG).show();
            }
            break;
        }
        finish();
    }
}
