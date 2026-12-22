// Coordinates in tools/angles.py refer to these exact resized files.
export const photos={
 Prins:{title:'Front|Դիմացից',file:'prins.jpg',credit:'Marco Prins · Livius · CC0',source:'https://www.livius.org/pictures/turkey/sadak-satala/satala-anahita-aphrodite/'}
}
for(const [id,title,suffix] of [
 ['Low','Low angle|Ներքևից','.2'],['Turn','Three-quarter|Երեք քառորդ',''],
 ['Side','Side|Կողքից','.5'],['Detail','Close-up|Խոշոր պլան','.7']
]){
 photos[id]={title,file:'views/'+id+'.jpg',credit:'Yerevantsi · CC BY 4.0',source:'https://commons.wikimedia.org/wiki/File:Satala_Aphrodite_Yerevan_2025'+suffix+'.jpg'}
}
