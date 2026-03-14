// Basic Formatting
function execCmd(command, value=null){ document.execCommand(command, false, value); }

// Insert Table
function insertTable(){
    let rows = prompt("Enter number of rows", 2);
    let cols = prompt("Enter number of columns", 2);
    if(rows > 0 && cols > 0){
        let table = "<table border='1' style='width:100%; border-collapse:collapse;'>";
        for(let i=0;i<rows;i++){
            table += "<tr>";
            for(let j=0;j<cols;j++){
                table += "<td>&nbsp;</td>";
            }
            table += "</tr>";
        }
        table += "</table><br/>";
        execCmd('insertHTML', table);
    }
}

// Insert Image
function insertImage(event){
    let file = event.target.files[0];
    if(file){
        let reader = new FileReader();
        reader.onload = function(e){
            execCmd('insertImage', e.target.result);
        }
        reader.readAsDataURL(file);
    }
}

// AJAX Quick Save
function saveNote(noteId){
    let content = document.getElementById('note-editor').innerHTML;
    fetch(`/notes/${noteId}/quick_save/`, {
        method: 'POST',
        headers:{
            'Content-Type':'application/json',
            'X-CSRFToken':'{{ csrf_token }}',
        },
        body: JSON.stringify({content: content})
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById('save-status').innerText = data.status;
        setTimeout(()=> document.getElementById('save-status').innerText='', 2000);
    })
    .catch(err => console.error(err));
}

// Quick Save Button
document.getElementById('quick-save-btn').addEventListener('click', ()=> saveNote({{ note.id }}));

// Auto-save every 10 seconds
setInterval(()=> saveNote({{ note.id }}), 10000);